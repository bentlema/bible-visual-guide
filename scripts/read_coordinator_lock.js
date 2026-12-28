// Use in the Coordinator's JS tool context with only the authenticated GET connector.
// One retry budget for the entire snapshot. No Git writes or credential handling.
async function readCoordinatorLock(fetchGitHub, sleep = ms => new Promise(r => setTimeout(r, ms)),
                                   withLineage = false) {
  const base = "https://api.github.com/repos/bentlema/bible-visual-guide-publisher/";
  const retry = [5000, 10000, 20000];
  const seed = "52fb5fdacf94cf709028e35349d94ee3b091703f";
  const tree = "31d775942546ff230307513f5f0cb33546018d99";
  const valid = s => typeof s === "string" && /^[a-f0-9]{40}$/.test(s);
  function requireOK(ok, why) { if (!ok) throw new Error(why); }
  async function read(path) {
    for (;;) {
      let result, failure;
      try { result = await fetchGitHub({url: base + path}); }
      catch (error) { failure = error; }
      if (!failure && result && !result.isError) {
        const raw = result.structuredContent?.content;
        if (typeof raw !== "string") return null;
        try { return JSON.parse(raw); } catch { throw new Error("Malformed lock response"); }
      }
      const status = Number(failure?.status ?? failure?.statusCode ?? result?.structuredContent?.status);
      const reason = String(failure?.code || failure?.message || result?.content?.[0]?.text || "");
      const transient = status === 408 || status === 429 || (status >= 500 && status < 600)
        || (!status && !/\b(?:401|403|404)\b/.test(reason) &&
            /\b(ETIMEDOUT|ECONNRESET|EAI_AGAIN|timed out|timeout|HTTP (408|429|5\d\d))\b/i.test(reason));
      requireOK(transient && retry.length, "Lock GET denied, unclassified or exhausted");
      await sleep(retry.shift());
    }
  }
  async function ref() {
    const r = await read("git/ref/heads/coordination/000003");
    requireOK(r?.ref === "refs/heads/coordination/000003" && r.object?.type === "commit"
              && valid(r.object.sha), "Unverified coordination ref");
    return r.object.sha;
  }
  async function commit(sha) {
    // Never substitute fields from another result, another head or a summarized commit.
    const first = await read("git/commits/" + sha);
    const incomplete = !first?.sha || !first.tree?.sha || !first.message || first.parents == null;
    if (first?.sha != null) requireOK(first.sha === sha, "Git Data SHA mismatch");
    if (first?.tree?.sha != null) requireOK(first.tree.sha === tree, "Lock tree mismatch");
    const c = incomplete ? await read("commits/" + sha) : first;
    const data = incomplete ? c?.commit : c;
    requireOK(c?.sha === sha && data?.tree?.sha === tree && typeof data.message === "string"
      && Array.isArray(c.parents) && c.parents.every(p => valid(p?.sha) && p.sha !== sha)
      && (sha === seed || c.parents.length === 1), "Incomplete or wrong lock commit");
    if (incomplete) {
      requireOK((first?.message == null || first.message === data.message) &&
        (first?.parents == null || (Array.isArray(first.parents) && first.parents.length === c.parents.length &&
          first.parents.every((p,i) => p?.sha === c.parents[i].sha))), "Contradictory lock metadata");
    }
    const entry = {sha, tree: {sha: tree}, parents: c.parents.map(p => ({sha: p.sha})), message: data.message};
    if (withLineage) entry.committed_at = data.committer?.date;
    return entry;
  }
  async function pairedRelease(current) {
    if (current.sha !== seed && current.message.startsWith("000003 release ")) {
      const previous = await commit(current.parents[0].sha);
      requireOK(previous.message === current.message.replace(" release ", " acquire "),
                "Unpaired lock release");
    }
    if (/^000003 v[23] /.test(current.message)) {
      const prefix = current.message.slice(0, 10);
      const state = JSON.parse(current.message.slice(10));
      requireOK(state.parent === current.parents[0].sha, "Unbound ownership record");

      if (state.state === "released") {
        const prior = await commit(state.parent);
        requireOK(prior.message.startsWith(prefix), "Unpaired ownership release");
        const held = JSON.parse(prior.message.slice(10));
        requireOK(held.parent === prior.parents[0].sha && held.state === "idle" &&
          ["task", "run", "token", "started", "deadline", "guide", "publisher"].every(k =>
            typeof state[k] === "string" && state[k] === held[k]), "Wrong release owner");
        if (prefix === "000003 v3 ") {
          requireOK(state.closing === true && typeof held.closing === "boolean" &&
            "slot" in state && state.slot === held.slot && state.phase === "closeout" &&
            state.transaction === "none", "Wrong release slot or phase");
        }
        return prior;
      }
    }
  }
  const head = await ref();
  const current = await commit(head);
  let prior = await pairedRelease(current);
  if (withLineage && current.message.startsWith("000003 v3 ")) {
    const prefix = "000003 v3 ";
    const state = JSON.parse(current.message.slice(10));
    // Fetch only on a clock discrepancy or an explicit health audit. The Python
    // policy checks the full transition order, acquisition time and scheduler data.
    current.lineage = [];
    let tip = state;
    while (!(tip.state === "idle" && tip.phase === "preflight" && tip.transaction === "none")) {
      requireOK(current.lineage.length < 128, "Missing acquisition");
      const entry = prior || await commit(tip.parent);
      prior = null;
      requireOK(entry.message.startsWith(prefix), "Mixed lock history");
      tip = JSON.parse(entry.message.slice(10));
      requireOK(tip.parent === entry.parents[0].sha &&
        ["task", "run", "token", "started", "deadline", "slot"].every(k => tip[k] === state[k]),
        "Changed ownership in lock history");
      current.lineage.push(entry);
    }
    current.boundary = await commit(tip.parent);
    await pairedRelease(current.boundary);
  }
  requireOK(await ref() === head, "Lock changed during lookup");
  return current;
}
if (typeof module !== "undefined") module.exports = readCoordinatorLock;
