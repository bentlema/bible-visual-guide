// One bounded step only. The same entry identity must survive the whole repair.
// No acquisition, credentials, artifact access, render, read, ticket or upload.
async function finishRosters(entry, action, {get, read, audit, context, propose, create, update}) {
  const repo = "bentlema/bible-visual-guide-publisher";
  const tree = "31d775942546ff230307513f5f0cb33546018d99";
  const valid = sha => typeof sha === "string" && /^[0-9a-f]{40}$/.test(sha);
  const check = (ok, msg) => { if (!ok) throw new Error(msg); };
  const state = c => {
    check(c?.message?.startsWith("000003 v3 ") && valid(c.sha) && c.tree?.sha === tree &&
          c.parents?.length === 1, "Unbound lock");
    const s = JSON.parse(c.message.slice(10));
    check(s.parent === c.parents[0].sha && s.phase === "metadata" &&
          s.transaction === entry.transaction && s.run === entry.terminal_row.id,
          "Unexpected transaction");
    return s;
  };
  check(["promote","idle","release"].includes(action) && valid(entry.busy_sha) &&
    valid(entry.expected_lock) && entry.run_id !== entry.terminal_row.id, "Invalid repair");
  const commit = await read(true);
  const tip = state(commit);
  const leaf = action === "release" ? commit.lineage[0] : commit;
  const busy = state(leaf);
  check(commit.sha === entry.expected_lock && leaf.sha === entry.busy_sha && busy.state === "busy" &&
        (action !== "release" || (tip.state === "idle" && tip.closing)), "Moved lock");
  let begin = busy;
  for (const revision of commit.lineage.slice(action === "release" ? 1 : 0)) {
    if (JSON.parse(revision.message.slice(10)).state !== "busy") break;
    begin = state(revision);
  }
  const source = {transaction:entry.transaction, guideBase:begin.guide, publisherBase:begin.publisher,
    guideHead:entry.guide, publisherHead:entry.publisher};
  async function unchanged() {
    const lock = await read(false);
    check(lock?.sha === commit.sha && lock.message === commit.message && lock.tree?.sha === tree &&
          lock.parents?.length === 1 && lock.parents[0].sha === tip.parent, "Lost repair fence");
  }
  async function fence() {
    // Both stage refs, real trees, all guard jobs, ancestry and outstanding jobs.
    const report = await audit(get, source);
    check(report.candidate === entry.candidate && report.landed === (action !== "promote"),
          "Reconcile changed publisher stage");
    const {task, guide, publisher, proof} = await context(report);
    check(guide === source.guideHead && publisher === source.publisherHead, "Main changed");
    const next = await propose({...entry, action, task, guide, publisher, proof, audit:report, commit});
    await unchanged();
    return next;
  }
  async function cas(args) {
    // Never issue another mutation on an exception. Read authoritative state below.
    try { return await update({repository_full_name:repo, ...args}); } catch { return null; }
  }
  function response(result) {
    check(!result?.isError && [true,undefined].includes(result?.structuredContent?.success),
          "Contradictory response. Reconcile exact outcome");
  }
  const next = await fence();
  if (action === "promote") {
    check(valid(entry.candidate) && entry.publisher === begin.publisher &&
          next.branch_name === "main" && next.force === false &&
          next.expected_sha === begin.publisher && next.sha === entry.candidate, "Wrong candidate");
    const result = await cas({branch_name:"main", force:false, expected_sha:begin.publisher, sha:entry.candidate});
    const raw = await get({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/main"});
    const ref = JSON.parse(raw.structuredContent.content);
    check(!raw.isError && ref.ref === "refs/heads/main" && ref.object?.type === "commit" &&
          ref.object.sha === entry.candidate, "Unconfirmed promotion");
    await unchanged();
    response(result);
    return {publisher:entry.candidate, expected_lock:commit.sha, wait_for_guard:true};
  }
  function child(proposal) {
    check(proposal.parent_sha === commit.sha && proposal.tree_sha === tree &&
          proposal.message?.startsWith("000003 v3 "), "Wrong child");
    const s = JSON.parse(proposal.message.slice(10));
    check(s.parent === commit.sha && s.closing === true && s.guide === entry.guide &&
          s.publisher === entry.candidate && ["task","run","slot","started","deadline","token"]
          .every(k => s[k] === busy[k]) && (action === "idle" ?
          s.state === "idle" && s.phase === "metadata" && s.transaction === entry.transaction :
          s.state === "released" && s.phase === "closeout" && s.transaction === "none"),
          "Invalid terminal checkpoint");
    return s;
  }
  const intended = child(next);
  let made;
  try { made = await create({repository_full_name:repo, parent_sha:commit.sha, tree_sha:tree, message:next.message}); }
  catch { throw new Error("Unconfirmed child. Do not retry"); }
  const sha = made?.structuredContent?.sha;
  check(!made?.isError && valid(sha) && sha !== commit.sha, "Unconfirmed child. Do not retry");
  const again = child(await fence());
  check(JSON.stringify({...again, heartbeat:intended.heartbeat}) === JSON.stringify(intended),
        "Changed repair plan");
  const result = await cas({branch_name:"coordination/000003", expected_sha:commit.sha, sha, force:false});
  const after = await read(true);
  check(after.sha === sha && after.message === next.message && after.tree?.sha === tree &&
        after.parents?.length === 1 && after.parents[0].sha === commit.sha, "Unconfirmed repair");
  response(result);
  return {expected_lock:sha, state:intended.state};
}
if (typeof module !== "undefined") module.exports = finishRosters;
