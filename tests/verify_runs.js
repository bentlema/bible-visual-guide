const assert = require("node:assert/strict");
const verify = require("../scripts/verify_runs.js");

const owner = {login:"bentlema", id:4292450};
const aws = "Run aws-actions/configure-aws-credentials@789683517d297d8e6dae7a179e3ab5483a61a739";
const checkout = "Run actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1";
const commit = n => n.toString(16).padStart(40,"0");
const rows = Array.from({length:18}, (_,i) => ({
  issuer_run:2*i+1, issuer_commit:commit(2*i+1),
  verification_run:2*i+2, verification_commit:commit(2*i+2)
}));

function response({url}) {
  const [,suffix,idText,jobs] = url.match(
    /^https:\/\/api\.github\.com\/repos\/bentlema\/bible-visual-guide(-publisher)?\/actions\/runs\/(\d+)(\/jobs)?$/);
  const id = Number(idText), sha = commit(id), privateRepo = !!suffix;
  assert.equal(privateRepo, id % 2 === 1);
  const repo = {id:privateRepo ? 1505070437 : 1490200644, owner, private:privateRepo,
                full_name:"bentlema/bible-visual-guide" + (suffix || "")};
  const name = privateRepo ? "Request a private production upload ticket" : "Verify a production asset automatically";
  const success = {status:"completed", conclusion:"success"};
  const common = {...success, run_attempt:1, head_branch:"main", head_sha:sha};
  const prefix = ".github/workflows/asset-production-";
  if (!jobs) {
    const worker = prefix + (privateRepo ? "ticket-issue" : "verify") + ".yml";
    return {...common, name, id, repository:repo, head_repository:repo, event:"push", actor:owner,
      triggering_actor:owner, workflow_id:privateRepo ? 462079407 : 462080570,
      path:prefix + (privateRepo ? "ticket-request" : "receipt") + ".yml", head_commit:{id:sha},
      referenced_workflows:[{path:repo.full_name+"/"+worker+"@"+sha, ref:"refs/heads/main", sha}]};
  }
  const job = (key,label,steps) => ({...common, id:key, run_id:id, workflow_name:name, name:label,
    steps:steps.map((s,i) => ({...success, name:s, number:i+1}))});
  const list = privateRepo ? [
    job(10,"issue / staging",["Load the check from the previous main commit",
                      "Require a completed owner staging guard before this push"]),
    job(11,"issue / sign",[checkout,"Verify publisher request and guide authorization on main before AWS",
      "Install signer dependencies",aws,"Recheck both main branches and sign one private upload ticket",
      "Deliver ticket as private artifact"])
  ] : [job(12,"verify / readback",[checkout,"Validate exact request and provenance before assuming role",aws,
                                    "Verify exact production S3 version (metadata output only)"])];
  return {jobs:list, total_count:list.length};
}

async function audit(input, mutate, count={active:0,peak:0,calls:0}) {
  return verify(async request => {
    assert.deepEqual(Object.keys(request),["url"]);
    count.calls++;
    count.peak = Math.max(count.peak, ++count.active);
    await new Promise(resolve => setImmediate(resolve));
    count.active--;
    const value = structuredClone(response(request));
    if (mutate) mutate(value,request.url);
    return {structuredContent:{content:JSON.stringify(value)}};
  },input);
}
(async () => {
  const count = {active:0,peak:0,calls:0};
  assert.deepEqual(await audit(rows,null,count),{assets:18,runs:36,jobs:54,reads:72,advisory_only:true});
  assert.deepEqual(count,{active:0,peak:4,calls:72});
  for (const bad of [[],rows.concat(rows[0]),[rows[0],rows[0]],[{}],[null],
    [{...rows[0],issuer_run:"1"}],[{...rows[0],verification_commit:"x"}],
    [{...rows[0],issuer_run:1.5}],[rows[0],{...rows[1],issuer_commit:commit(1)}]]) {
    await assert.rejects(audit(bad,null,count),/Invalid/);
    assert.equal(count.calls,72);
  }

  for (const change of [
    r=>r.actor.id++,r=>r.triggering_actor.login="other",r=>r.id++,r=>r.run_attempt++,
    r=>r.repository.id++,r=>r.repository.owner.id++,r=>r.head_repository.full_name="other",
    r=>r.workflow_id++,r=>r.path="other",r=>r.head_sha=commit(99),r=>r.head_commit.id=commit(99),
    r=>r.event="pull_request",r=>r.head_branch="stage",r=>r.status="waiting",
    r=>r.conclusion="failure",r=>r.referenced_workflows[0].sha=commit(99),
    r=>r.referenced_workflows[0].ref="refs/heads/other",r=>r.referenced_workflows[0].path="other",
  ]) {
    await assert.rejects(audit([rows[0]],(r,url)=>{ if(url.endsWith("/2")) change(r); }),/verification run mismatch/);
  }
  for (const change of [
    b=>b.total_count++, b=>b.jobs.pop(), b=>b.jobs[0].name="other", b=>b.jobs[0].run_id++,
    b=>b.jobs[0].run_attempt++, b=>b.jobs[0].conclusion="failure", b=>b.jobs[0].head_sha=commit(99),
    b=>b.jobs[0].steps.pop(), b=>b.jobs[0].steps[1].conclusion="skipped",
    b=>b.jobs[0].steps.reverse(), b=>b.jobs[0].steps.push(b.jobs[0].steps[0])
  ]) {
    for (const n of [1,2])
      await assert.rejects(audit([rows[0]],(r,url)=>{ if(url.endsWith("/"+n+"/jobs")) change(r); }),/jobs/);
  }
  const interrupted = {active:0,peak:0,calls:0};
  await assert.rejects(audit(rows,(_,url)=>{ if(url.endsWith("/1")) throw Error("SECRET"); },interrupted),
                       {message:"Asset 1 issuer run unavailable"});
  assert.deepEqual(interrupted,{active:0,peak:4,calls:4});
  for (const reply of [{isError:true},{structuredContent:{content:"private response"}}])
    await assert.rejects(verify(async()=>reply,[rows[0]]),{message:"Asset 1 issuer run unavailable"});
})().catch(e=>{console.error(e);process.exitCode=1;});
