// Only for the continuous execution holding these three private values. No takeover.
// read(full) calls readCoordinatorLock(get, undefined, full). context()
// supplies fresh task, guide and publisher, plus full reconciliation proof for idle.
// propose(bundle, action) invokes run_lock.py, the sole transition policy.
async function closeCoordinator({run_id, token, owned_sha}, {read, context, propose, create, update}) {
  const repository_full_name = "bentlema/bible-visual-guide-publisher";
  const tree = "31d775942546ff230307513f5f0cb33546018d99";
  const valid = s => typeof s === "string" && /^[a-f0-9]{40}$/.test(s);
  function check(ok, why) { if (!ok) throw new Error(why); }
  function record(message) {
    check(typeof message === "string" && /^000003 v[23] /.test(message), "Unknown lock format");
    let data;
    try { data = JSON.parse(message.slice(10)); } catch { throw new Error("Invalid lock record"); }
    check(data?.run === run_id && data.token === token, "Wrong closeout owner");
    return data;
  }
  async function exact(sha, parent, message, full = false) {
    const c = await read(full);
    check(valid(sha) && c?.sha === sha && c.tree?.sha === tree && Array.isArray(c.parents) &&
      c.parents.length === 1 &&
      c.parents[0]?.sha === parent && c.message === message, "Closeout readback mismatch");
    return c;
  }
  let commit = await read();
  check(valid(owned_sha) && commit?.sha === owned_sha, "Lost closeout fence");
  async function advance(action) {
    const {phase, transaction, started} = record(commit.message);
    const fresh = await context(action, commit);
    check(action !== "idle" || fresh.proof, "Missing idle proof");
    const row = fresh.task.run_details.run_history.runs.find(r => r.id === run_id);
    // Compare strings conservatively (including microseconds). Python compares UTC instants.
    if (row?.started_at?.replace(/Z$/, "+00:00") !== started) {
      commit = await exact(commit.sha, commit.parents[0].sha, commit.message, true);
    }
    const {parent_sha, tree_sha, message} = await propose({
      ...fresh, commit, run_id, token, owned_sha: commit.sha, phase, transaction
    }, action);
    const next = record(message);
    check(parent_sha === commit.sha && tree_sha === tree && next.parent === parent_sha &&
      next.state === (action === "idle" ? "idle" : "released") &&
      next.guide === fresh.guide && next.publisher === fresh.publisher, "Wrong closeout proposal");
    const fence = () => exact(parent_sha, commit.parents[0].sha, commit.message);
    await fence();
    let result;
    try { result = await create({repository_full_name, parent_sha, tree_sha, message}); }
    catch { throw new Error("Uncertain closeout commit. Stop without retry"); }
    const sha = result?.structuredContent?.sha;
    check(!result?.isError && valid(sha) && sha !== parent_sha, "Unconfirmed closeout commit");
    await fence();
    // A lost CAS response is conclusive only if this exact child is now the head.
    let outcome;
    try {
      outcome = await update({repository_full_name, branch_name: "coordination/000003",
        sha, expected_sha: parent_sha, force: false});
    } catch { /* Read back once. Never repeat either mutation. */ }
    commit = await exact(sha, parent_sha, message);
    check(outcome?.structuredContent?.success !== false, "Conflicting closeout response");
  }
  if (record(commit.message).state === "busy") await advance("idle");
  check(record(commit.message).state === "idle", "Not an owned idle boundary");
  const idle_sha = commit.sha;
  await advance("release");
  return {idle_sha, released_sha: commit.sha};
}
if (typeof module !== "undefined") module.exports = closeCoordinator;
