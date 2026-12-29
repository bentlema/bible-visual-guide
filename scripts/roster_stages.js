// Read-only proof for one isolated, two-repository roster rotation. No writes.
// Require separate lock ownership, policy / approval checks and fresh heads for promotion.
async function auditRosterStages(fetchGitHub, {transaction, guideBase, publisherBase, guideHead, publisherHead}) {
  const check = (ok, why) => { if (!ok) throw new Error(why); };
  const valid = x => typeof x === "string" && /^[0-9a-f]{40}$/.test(x);
  const owner = user => user?.id === 4292450 && user.login === "bentlema";
  const integer = n => Number.isSafeInteger(n) && n > 0;
  function timestamp(s) {
    const ms = Date.parse(s);
    check(typeof s === "string" && Number.isFinite(ms) &&
          new Date(ms).toISOString() === s.replace(/Z$/, ".000Z"), "Missing or invalid UTC evidence");
    return ms;
  }
  async function parallel(reads) {
    const results = await Promise.allSettled(reads);
    const failure = results.find(r => r.status === "rejected");
    if (failure) throw failure.reason;
    return results.map(r=>r.value);
  }
  const guide = "bentlema/bible-visual-guide", publisher = guide + "-publisher";
  const manifest = "production/portraits/active-s3.json", reader = "releases/batch-reader.json";
  const branch = "media-stage/" + transaction;
  check(typeof transaction === "string" && /^[a-z0-9]+(?:-[a-z0-9]+)+$/.test(transaction) &&
        transaction.length <= 128 && [guideBase,publisherBase,guideHead,publisherHead].every(valid) &&
        guideHead !== guideBase, "Invalid rotation identity");

  async function read(repo, path, raw = false) {
    try {
      const result = await fetchGitHub({url:"https://api.github.com/repos/" + repo + "/" + path});
      const value = result?.structuredContent?.content;
      if (result?.isError || typeof value !== "string") throw new Error();
      return raw ? value : JSON.parse(value);
    } catch { throw new Error("Incomplete roster audit response for " + path.split("/")[0]); }
  }
  async function refs(repo, expected) {
    const main = await read(repo, "git/ref/heads/main");
    check(main?.ref === "refs/heads/main" && main.object?.type === "commit" && main.object.sha === expected,
          "Main moved during roster audit");
    const list = await read(repo, "git/matching-refs/heads/media-stage/");
    const prefix = "refs/heads/media-stage/";
    check(Array.isArray(list) && list.every(r => r?.ref?.startsWith(prefix) &&
          r.object?.type === "commit" && valid(r.object.sha)) &&
          new Set(list.map(r=>r.ref)).size === list.length, "Invalid staging survey");
    const map = new Map(list.map(r => [r.ref.slice(11), r.object.sha]));
    check(valid(map.get(branch)), "Missing exact stage");
    return map;
  }

  // Only three previously reconciled, non-ancestor guide drafts. Two historical
  // handoffs and a superseded release with the exact files activated by 78c5590.
  const archived = new Map([
    ["media-stage/numbers-34-two-rosters-001816","73314f065523b22d87f65ca378232d7b002e5656"],
    ["media-stage/portrait-throughput-study-20261221","3301894b5de5b6d189177729e2c8e480edb103bd"],
    ["media-stage/series-nemuel-handoff-235522","a512cf64ef402ed9a28174fc094fe06585908cc3"]
  ]);
  async function ancestry(repo, base, stages) {
    const pending = new Set();
    for (const [ref,sha] of stages) {
      if (ref === branch || (repo === guide && archived.get(ref) === sha)) continue;
      pending.add(sha);
    }
    const seen = new Set();
    for (let page = 1; pending.size; page++) {
      check(page <= 1000, "Excessive history");
      const rows = await read(repo, "commits?sha="+base+"&per_page=100&page="+page);
      check(Array.isArray(rows) && rows.length <= 100 && (page !== 1 || rows[0]?.sha === base),
            "Incomplete staging ancestry");
      for (const c of rows) {
        check(valid(c?.sha) && !seen.has(c.sha), "Ambiguous history page");
        seen.add(c.sha);
        pending.delete(c.sha);
      }
      check(rows.length === 100 || !pending.size, "Unresolved staging branch");
    }
  }
  // Use the commit's exact tree object, never a tree-ish resolved by the server.
  // Some authenticated Git Data responses omit fields. The REST fallback must
  // identify both objects itself and cannot override conflicting Git data.
  async function baseTree(repo, base) {
    const git = await read(repo, "git/commits/"+base);
    const id = git?.tree?.sha;
    check((git?.sha == null || git.sha === base) && (id == null || valid(id)), "Base commit mismatch");
    if (git?.sha === base && id != null) return id;
    const rest = await read(repo, "commits/"+base);
    const tree = rest?.commit?.tree?.sha;
    check(rest?.sha === base && valid(tree) && (id == null || id === tree), "Unverified base tree");
    return tree;
  }
  async function tree(repo, sha) {
    const data = await read(repo, "git/trees/"+sha+"?recursive=1");
    check(data?.sha === sha && data.truncated === false && Array.isArray(data.tree), "Partial tree");
    const files = new Map();
    for (const entry of data.tree) {
      check(typeof entry?.path === "string" && valid(entry.sha) && !files.has(entry.path), "Invalid tree");
      if (entry.type === "tree" && entry.mode === "040000") continue;
      check(entry.type === "blob" && ["100644","100755"].includes(entry.mode), "Unexpected file mode");
      files.set(entry.path,entry);
    }
    return files;
  }
  async function diff(repo, base, head, path, additions) {
    const [beforeID,c] = await parallel([baseTree(repo,base),read(repo,"commits/"+head)]);
    const afterID = c?.commit?.tree?.sha;
    check(c?.sha === head && owner(c.author) && owner(c.committer) &&
          Array.isArray(c.parents) && c.parents.length === 1 && c.parents[0].sha === base &&
          valid(afterID) && beforeID !== afterID && ![beforeID,afterID].some(id=>id===base||id===head) &&
          Array.isArray(c.files) && c.files.length === 1 + additions.size,
          "Invalid stage author, parent or diff");
    const [before,after] = await parallel([tree(repo,beforeID),tree(repo,afterID)]);
    const allowed = new Set([path,...additions]);
    for (const file of c.files) {
      const entry = after.get(file.filename);
      check(allowed.delete(file.filename) && entry?.mode === "100644" && entry.sha === file.sha &&
            (file.filename === path ? file.status === "modified" && before.get(path)?.mode === "100644"
            && before.get(path).sha !== entry.sha : file.status === "added" && !before.has(file.filename)),
            "Unexpected roster change");
    }
    check(before.size + additions.size === after.size && [...before].every(([name,old]) =>
      name === path || (old.sha === after.get(name)?.sha && old.mode === after.get(name)?.mode)),
      "Roster change contains unrelated files");
    return {old:before.get(path).sha, current:after.get(path).sha, tree:afterID,
            created:c.commit?.committer?.date};
  }
  function scopesFrom(raw) {
    let doc;
    try { doc = JSON.parse(raw); } catch { throw new Error("Invalid release JSON"); }
    const exact = (obj,keys) => obj && Object.keys(obj).sort().join() === keys;
    check(raw === JSON.stringify(doc,null,2)+"\n" && exact(doc,"decision,packets,purpose,schema") &&
          doc.schema === 1 && doc.decision === "approved" && doc.purpose === "read-verified-originals" &&
          Array.isArray(doc.packets) && doc.packets.length >= 1 && doc.packets.length <= 3,
          "Invalid release shape");
    const people = new Set(), scopes = new Set();
    const slug = s => typeof s === "string" && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s) && s.length <= 120;
    for (const row of doc.packets) {
      check(exact(row,"members,release_sha256,scope") && slug(row.scope) &&
            /^[0-9]{8}-[a-z0-9]+-/.test(row.scope) && !scopes.has(row.scope) &&
            typeof row.release_sha256 === "string" && /^[0-9a-f]{64}$/.test(row.release_sha256) &&
            Array.isArray(row.members) && row.members.length === 8, "Invalid release roster");
      scopes.add(row.scope);
      for (const item of row.members) {
        check(Array.isArray(item) && item.length === 3 && slug(item[0]) && !people.has(item[0]) &&
              slug(item[1]) && item[2] === 1, "Ineligible member");
        people.add(item[0]);
      }
    }
    return [...scopes];
  }
  const ids = new Set();
  async function checks(repo, head, commit, landed) {
    const data = await read(repo,"actions/runs?head_sha="+head);
    const runs = data?.workflow_runs, priv = repo === publisher;
    const expected = priv ? (landed ? 2 : 1) : 3;
    check(Array.isArray(runs) && runs.length === expected && data.total_count === expected,
          "Missing, extra or pending workflow");
    const source = r => r?.full_name === repo && r.id === (priv ? 1505070437 : 1490200644) &&
      r.private === priv && owner(r.owner);
    async function job(stage, validation) {
      const ref = stage ? branch : "main";
      const id = validation ? 447268446 : priv ? 462902579 : 462021473;
      const name = validation ? "Validate Visual Bible" : "Off-Git media boundary";
      const path = ".github/workflows/" + (validation ? "validate.yml" : "off-git-media-guard.yml");
      const good = r => r?.head_branch === ref && r.head_sha === head && r.run_attempt === 1 &&
          r.status === "completed" && r.conclusion === "success";
      const run = runs.find(r=>r?.head_branch === ref && r.workflow_id === id);
      check(valid(commit.tree) && good(run) && integer(run.id) && !ids.has(run.id) &&
            run.path === path && run.name === name && run.event === "push" &&
            run.head_commit?.id === head && run.head_commit.tree_id === commit.tree &&
            source(run.repository) && source(run.head_repository) && owner(run.actor) && owner(run.triggering_actor),
            "Untrusted or unsuccessful workflow");
      check(timestamp(commit.created) <= timestamp(run.created_at) &&
            timestamp(run.created_at) <= timestamp(run.updated_at), "Invalid workflow chronology");
      ids.add(run.id);
      const result = await read(repo,"actions/runs/"+run.id+"/jobs");
      const j = result?.jobs?.[0];
      check(result?.total_count === 1 && Array.isArray(result.jobs) && result.jobs.length === 1 && good(j) && integer(j.id) &&
            j.run_id === run.id && j.workflow_name === name && j.name === (validation ? "validate" : "guard")
            && Array.isArray(j.steps) && j.steps.every(s=>["success","skipped"].includes(s.conclusion)),
            "Invalid workflow job");
      const required = validation ? ["Install portrait image decoders",
        "Rehearse historical retirement and validate legacy readers offline",
        "Report pending portrait reviews from final receipts"] :
        ["Guard regression tests", stage ? "Check staged transaction against main even before activation" :
        priv ? "Validate all private publisher changes" : "Check all new commits on main and pull requests"];
      const selected = j.steps.filter(s=>required.includes(s.name));
      check(selected.length === required.length && selected.every((s,i)=>s.name===required[i] &&
          s.status==="completed" && s.conclusion==="success" && integer(s.number) &&
          (!i || selected[i-1].number<s.number)), "Mandatory step absent or skipped");
      return run;
    }
    const stage = await job(true,false);
    const main = landed ? await job(false,false) : null;
    const validation = priv ? null : await job(false,true);
    return {stage, main, validation};
  }

  const [gs,ps] = await parallel([refs(guide,guideHead),refs(publisher,publisherHead)]);
  const candidate = ps.get(branch), landed = candidate === publisherHead;
  check(gs.get(branch) === guideHead && candidate !== publisherBase && (landed || publisherHead === publisherBase),
        "Unexpected stage or main heads");
  const [left,right] = await parallel([read(guide,"contents/"+manifest+"?ref="+guideHead,true),
                                         read(publisher,"contents/"+reader+"?ref="+candidate,true)]);
  check(left === right, "Different release bytes");
  const scopes = scopesFrom(left);
  const additions = new Set(scopes.flatMap(scope=>[
    "docs/portrait-authorizations/"+scope+".json", "docs/portrait-authorizations/"+scope+"-inputs.json",
    ...["batch-release","review","storage-plan"].map(file=>"production/portraits/"+scope+"/"+file+".json")
  ]));
  const [gd,pd] = await parallel([diff(guide, guideBase, guideHead, manifest, additions),
                                    diff(publisher, publisherBase, candidate, reader, new Set())]);
  check(gd.old === pd.old && gd.current === pd.current, "Release blob mismatch");
  await parallel([ancestry(guide,guideBase,gs),ancestry(publisher,publisherBase,ps)]);
  const [gc,pc] = await parallel([checks(guide,guideHead,gd,true),checks(publisher,candidate,pd,landed)]);
  const guideStageStarted = gc.stage.created_at, publisherStageStarted = pc.stage.created_at;
  check(timestamp(guideStageStarted) <= timestamp(publisherStageStarted), "Publisher stage preceded guide stage");
  const staged = Math.max(timestamp(gc.stage.updated_at),timestamp(pc.stage.updated_at));
  // GitHub push-run creation is independent of the client-supplied commit time.
  // Both main workflows must have been observed before a scheduler restart.
  const guidePushed = [gc.main.created_at,gc.validation.created_at].sort()[1];
  for (const run of [gc.main,gc.validation]) {
    check(timestamp(run.created_at) >= staged + 2000, "Guide push preceded staging guard");
    if (landed) check(timestamp(pc.main.created_at) > timestamp(run.updated_at),
                      "Publisher push preceded guide checks");
  }
  for (const status of ["waiting","requested","pending","queued","in_progress"]) {
    await parallel([guide,publisher].map(async repo=>{
      const r = await read(repo,"actions/runs?status="+status+"&per_page=1");
      check(r?.total_count === 0 && r.workflow_runs?.length === 0, "Active workflow or incomplete survey");
    }));
  }
  const [g2,p2] = await parallel([refs(guide,guideHead),refs(publisher,publisherHead)]);
  const same = (a,b) => a.size === b.size && [...a].every(([k,v]) => b.get(k) === v);
  check(same(gs,g2) && same(ps,p2), "Stage changed during audit");
  return {transaction,guideBase,publisherBase,guideHead,publisherHead,candidate,landed,manifestBlob:gd.current,
          guideCreated:gd.created,publisherCreated:pd.created,guideStageStarted,publisherStageStarted,guidePushed,
          scopes,guideStageRun:gc.stage.id,publisherStageRun:pc.stage.id,guideGuardRun:gc.main.id,
          guideValidationRun:gc.validation.id,publisherGuardRun:pc.main?.id ?? null,advisory_only:true};
}
if (typeof module !== "undefined") module.exports = auditRosterStages;
