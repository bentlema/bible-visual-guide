// Read-only GitHub Actions evidence check for one ordered transaction_recovery
// snapshot. Pass the authenticated GitHub GET connector, never a token.
async function verifyRuns(fetchGitHub, verified) {
  const guide = "bentlema/bible-visual-guide";
  const checkout = "Run actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1";
  const aws = "Run aws-actions/configure-aws-credentials@789683517d297d8e6dae7a179e3ab5483a61a739";
  const policies = [
    {role: "issuer", repo: guide + "-publisher", id: 1505070437, private: true,
     workflow: 462079407, name: "Request a private production upload ticket",
     caller: "ticket-request", worker: "ticket-issue", jobs: {
       "issue / staging": ["Load the check from the previous main commit",
                           "Require a completed owner staging guard before this push"],
       "issue / sign": [checkout, "Verify publisher request and guide authorization on main before AWS",
                        "Install signer dependencies", aws,
                        "Recheck both main branches and sign one private upload ticket",
                        "Deliver ticket as private artifact"]
     }},
    {role: "verification", repo: guide, id: 1490200644, private: false,
     workflow: 462080570, name: "Verify a production asset automatically",
     caller: "receipt", worker: "verify", jobs: {
       "verify / readback": [checkout, "Validate exact request and provenance before assuming role",
                             aws, "Verify exact production S3 version (metadata output only)"]
     }}
  ];
  const validID = id => Number.isSafeInteger(id) && id > 0;
  const owner = o => o?.login === "bentlema" && o.id === 4292450;
  const success = o => o?.status === "completed" && o.conclusion === "success";
  const workflow = name => ".github/workflows/asset-production-" + name + ".yml";
  const seen = new Set();
  function check(ok, reason) { if (!ok) throw new Error(reason); }

  // Freeze all four identifiers per asset before any I/O. Never follow a supplied URL.
  check(Array.isArray(verified) && verified.length > 0 && verified.length <= 18, "Invalid audit size");
  const items = Array.from(verified, row => policies.map(policy => {
    const id = row?.[policy.role + "_run"], sha = row?.[policy.role + "_commit"];
    check(validID(id) && typeof sha === "string" && /^[a-f0-9]{40}$/.test(sha)
          && !seen.has(id) && !seen.has(sha), "Invalid or duplicate run evidence");
    seen.add(id);
    seen.add(sha);
    return {policy, id, sha};
  }));

  async function audit({policy: p, id, sha}, jobs, slot) {
    const label = "Asset " + slot + " " + p.role + (jobs ? " jobs" : " run");
    const url = "https://api.github.com/repos/" + p.repo + "/actions/runs/" + id + (jobs ? "/jobs" : "");
    let result;
    try {
      const response = await fetchGitHub({url});
      const body = response?.structuredContent?.content;
      if (response?.isError || typeof body !== "string") throw new Error();
      result = JSON.parse(body);
    } catch {
      throw new Error(label + " unavailable");
    }
    const onMain = v => success(v) && v.head_sha === sha && v.head_branch === "main" && v.run_attempt === 1;
    if (!jobs) {
      const repo = r => r?.id === p.id && r.full_name === p.repo && r.private === p.private && owner(r.owner);
      const uses = result?.referenced_workflows;
      check(onMain(result) && result.id === id && result.head_commit?.id === sha &&
        result.event === "push" && owner(result.actor) && owner(result.triggering_actor) &&
        repo(result.repository) && repo(result.head_repository) &&
        result.workflow_id === p.workflow && result.path === workflow(p.caller) && result.name === p.name &&
        Array.isArray(uses) && uses.length === 1 && uses[0]?.sha === sha && uses[0].ref === "refs/heads/main" &&
        uses[0].path === p.repo + "/" + workflow(p.worker) + "@" + sha, label + " mismatch");
      return;
    }
    const list = result?.jobs;
    check(Array.isArray(list) && result.total_count === list.length && list.length === Object.keys(p.jobs).length &&
          new Set(list.map(j => j?.id)).size === list.length, label + " incomplete");
    for (const [name, required] of Object.entries(p.jobs)) {
      const j = list.find(job => job?.name === name);
      check(onMain(j) && validID(j.id) && j.run_id === id && j.workflow_name === p.name &&
            Array.isArray(j.steps) && j.steps.every(success), label + " mismatch");
      const steps = j.steps.filter(s => required.includes(s.name));
      check(steps.length === required.length && steps.every((s,i) => s.name === required[i] &&
            validID(s.number) && (!i || s.number > steps[i-1].number)), label + " steps mismatch");
    }
  }

  // One slot at a time, four independent metadata reads. Drain even on failure.
  for (const [i, pair] of items.entries()) {
    const results = await Promise.allSettled(pair.flatMap(row =>
      [audit(row, false, i+1), audit(row, true, i+1)]));
    const failure = results.find(r => r.status === "rejected");
    if (failure) throw failure.reason;
  }
  const n = items.length;
  return {assets:n, runs:2*n, jobs:3*n, reads:4*n, advisory_only:true};
}
if (typeof module !== "undefined") module.exports = verifyRuns;
