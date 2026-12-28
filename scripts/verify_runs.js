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

// One advisory release snapshot from scripts/release_preflight.py. Pages cache only
// this call's authenticated run metadata. Always inspect every live job again.
async function verifyRelease(fetchGitHub, snapshot, scopes) {
  const guide = "bentlema/bible-visual-guide", publisher = guide + "-publisher";
  const base = "https://api.github.com/repos/";
  const sha = value => typeof value === "string" && /^[0-9a-f]{40}$/.test(value);
  const check = (ok, why) => { if (!ok) throw new Error(why); };
  const g = snapshot?.guide_head, p = snapshot?.publisher_head;
  check(sha(g) && sha(p) && snapshot.schema === 1 && snapshot.advisory_only === true &&
        typeof snapshot.manifest_sha256 === "string" && /^[0-9a-f]{64}$/.test(snapshot.manifest_sha256) &&
        Array.isArray(scopes) && scopes.length >= 1 && scopes.length <= 3 &&
        new Set(scopes).size === scopes.length && Array.isArray(snapshot.scopes) &&
        snapshot.scopes.length === scopes.length, "Incomplete release");
  const seen = new Set(), items = [];
  let assets = 0;
  for (const [i, scope] of scopes.entries()) {
    const row = snapshot.scopes[i];
    check(typeof scope === "string" && /^[0-9]{8}-[a-z0-9]+-[a-z0-9-]+$/.test(scope)
          && row?.scope === scope && row.guide_head === g && row.publisher_head === p
          && row.advisory_only === true && Array.isArray(row.verified) && row.verified.length <= 18
          && Number.isInteger(row.saved) && row.saved >= 0 && row.saved <= 8 && row.saved === row.charged
          && row.saved === Math.min(row.verified.length, 8)
          && row.verified_assets === row.verified.length - row.saved, "Incomplete scope");
    const widths = row.groups;
    if (widths !== undefined) {
      check(Array.isArray(widths) && widths.length > 0 && widths.length <= 3 &&
            widths.every((n,j) => n === [4,4,2][j]) &&
            widths.reduce((a,b) => a+b, 0) === row.verified_assets && row.saved === 8,
            "Incomplete review groups");
    }
    assets += row.verified.length;
    for (const [slot, source] of row.verified.entries()) {
      if (widths && slot >= 8 && slot % 4 !== 0) {
        check(Object.entries(items.at(-1)).every(([key, value]) => source?.[key] === value),
              "Mixed review group runs");
        continue;
      }
      const item = {};
      for (const role of ["issuer", "verification"]) {
        const id = source?.[role + "_run"], commit = source?.[role + "_commit"];
        check(Number.isSafeInteger(id) && id > 0 && sha(commit) && !seen.has(id) && !seen.has(commit),
              "Invalid or duplicate release evidence");
        seen.add(id);
        seen.add(commit);
        item[role + "_run"] = id;
        item[role + "_commit"] = commit;
      }
      items.push(item);
    }
  }

  let reads = 0;
  const get = request => { reads++; return fetchGitHub(request); };
  async function drain(promises) {
    const results = await Promise.allSettled(promises);
    const failed = results.find(r => r.status === "rejected");
    if (failed) throw failed.reason;
  }
  async function read(url, label) {
    try {
      const reply = await get({url});
      if (reply?.isError || typeof reply?.structuredContent?.content !== "string") throw new Error();
      return JSON.parse(reply.structuredContent.content);
    } catch {
      throw new Error(label + " unavailable");
    }
  }
  const repos = [[guide, g], [publisher, p]];
  async function heads() {
    await drain(repos.map(async ([repo, expected]) => {
      const ref = await read(base + repo + "/git/ref/heads/main", "Main ref");
      check(ref?.ref === "refs/heads/main" && ref.object?.type === "commit" && ref.object.sha === expected,
            "Main changed during preflight");
    }));
  }
  await heads();
  const cache = new Map();
  const url = (repo, id) => base + repo + "/actions/runs/" + id;
  if (items.length > 1) {
    await drain(repos.map(async ([repo]) => {
      // Never use page membership to infer absence. Older runs use direct GETs.
      const page = await read(base + repo + "/actions/runs?branch=main&event=push&per_page=100", "Run page");
      check(Array.isArray(page?.workflow_runs) && Number.isSafeInteger(page.total_count) &&
            page.workflow_runs.length === Math.min(100, page.total_count), "Incomplete run page");
      for (const run of page.workflow_runs) {
        check(Number.isSafeInteger(run?.id) && run.id > 0 && !cache.has(url(repo, run.id)),
              "Ambiguous run page");
        if (seen.has(run.id)) cache.set(url(repo, run.id), JSON.stringify(run));
      }
    }));
  }
  function fresh(request) {
    const content = cache.get(request.url);
    return content ? {structuredContent:{content}} : get(request);
  }
  // Each page hit still costs two job GETs per asset. Any miss reserves all four.
  const hit = item => cache.has(url(publisher, item.issuer_run)) && cache.has(url(guide, item.verification_run));
  for (let i = 0; i < items.length;) {
    const width = hit(items[i]) && items[i+1] && hit(items[i+1]) ? 2 : 1;
    const batch = items.slice(i, i + width);
    await drain(batch.map(async (item, k) => {
      try { await verifyRuns(fresh, [item]); }
      catch (error) { throw new Error("Release item " + (i+k+1) + " " + error.message); }
    }));
    i += width;
  }
  await heads();
  return {assets, runs:2*items.length, jobs:3*items.length, reads, advisory_only:true};
}
if (typeof module !== "undefined") module.exports.release = verifyRelease;

// Optional in-process accelerator for the immutable portion of a prior complete
// survey. The caller must still reconcile the listed changes and every live
// job, stage, ref, read, hold and effect before declaring another boundary.
function historyWindow(fetchGitHub) {
  const guide = "bentlema/bible-visual-guide";
  const sha = x => typeof x === "string" && /^[a-f0-9]{40}$/.test(x);
  const pattern = [
    /^(?:publication\/production-verification-requests\/[0-9a-f-]{36}|production\/portraits\/(?:keys\/[a-z0-9-]+\/(?:asset-plan|receipt)|[a-z0-9-]+\/(?:charges|receipts)\/[a-z0-9-]+))\.json$/,
    /^requests\/(?:production-tickets|batch-read)\/[0-9a-f-]{36}\.json$/
  ];
  let base;
  const key = report => [report.guide_head, report.publisher_head, report.manifest_sha256];
  return {
    // Call only after the complete independent audit succeeded, never for a hold.
    remember(report) {
      const [g,p,m] = key(report);
      if (!sha(g) || !sha(p) || typeof m !== "string" || !/^[0-9a-f]{64}$/.test(m) ||
          report.schema !== 1 || report.advisory_only !== true) throw Error("Invalid baseline");
      base = [g,p,m];
    },
    async changes(report) {
      const prior = base;
      base = undefined; // Never retain a failed, interrupted or unconfirmed window.
      const next = key(report);
      const full = {full:true, advisory_only:true};
      if (!prior || next[2] !== prior[2] || !next.slice(0,2).every(sha)) return full;
      const changes = [[], []];
      try {
        for (const i of [0,1]) {
          let head = next[i];
          while (head !== prior[i]) {
            if (changes[i].length >= 8) return full;
            const repo = guide + (i ? "-publisher" : "");
            const r = await fetchGitHub({url:"https://api.github.com/repos/"+repo+"/commits/"+head});
            if (r?.isError) return full;
            const c = JSON.parse(r.structuredContent.content);
            if (c.sha !== head || c.parents?.length !== 1 || !sha(c.parents[0].sha) ||
                !Array.isArray(c.files) || !c.files.length || c.files.length > (i ? 1 : 4) ||
                !c.files.every(f => f.status === "added" && sha(f.sha) && pattern[i].test(f.filename)))
              return full;
            changes[i].unshift({head, additions:c.files.map(f => [f.filename, f.sha])});
            head = c.parents[0].sha;
          }
        }
      } catch { return full; }
      return {full:false, advisory_only:true, guide:changes[0], publisher:changes[1]};
    }
  };
}
if (typeof module !== "undefined") module.exports.historyWindow = historyWindow;
