const assert = require("node:assert/strict");
const read = require("../scripts/read_coordinator_lock.js");
const sha = "a".repeat(40), parent = "b".repeat(40), prev = "c".repeat(40);
const tree = {sha: "31d775942546ff230307513f5f0cb33546018d99"};
const token = "dc737437-2279-4a83-abda-4b8b342fd71a";
const release = {sha, tree, message: "000003 release "+token, parents: [{sha: parent}]};
const acquire = {sha: parent, tree, message: "000003 acquire "+token, parents: [{sha: prev}]};
const ref = {ref:"refs/heads/coordination/000003", object:{type:"commit",sha}};
const reply = obj => ({structuredContent:{content:JSON.stringify(obj)}});
async function run(change, waits=[]) {
  let calls=0;
  return read(async ({url}) => {
    const c = url.endsWith(parent) ? acquire : release;
    const def = url.includes("git/ref/") ? ref : url.includes("git/commits/") ? c :
      {sha:c.sha, parents:c.parents, commit:{tree:c.tree, message:c.message}};
    return reply(change(url,def,++calls));
  }, async ms => waits.push(ms));
}
(async()=>{
  assert.deepEqual(await run((u,v)=>v), release);
  assert.deepEqual(await run((u,v)=>u.includes("git/commits/")?{sha:v.sha}:v),release);
  const v2 = (state, base, id=token) => ({...base,
    message:"000003 v2 "+JSON.stringify({state, parent:base.parents[0].sha, token:id,
      task:"fixture", run:"fixture", started:"a", deadline:"b", guide:prev, publisher:prev})});
  const released=v2("released",release);
  assert.deepEqual(await run((u,v,n)=>n===2?released:n===3?v2("idle",acquire):v), released);
  for (const wrong of [v2("busy",acquire), v2("idle",acquire,"different"), acquire])
    await assert.rejects(run((u,v,n)=>n===2?released:n===3?wrong:v));
  const delays=[];
  assert.deepEqual(await run((u,v,n)=>{if(n<=3) throw {status:503};return v},delays),release);
  assert.deepEqual(delays,[5000,10000,20000]);
  const exhausted=[];
  await assert.rejects(run(()=>{throw {status:429}},exhausted));
  assert.deepEqual(exhausted,delays);
  const permanent=[];
  await assert.rejects(run(()=>{throw {status:403}},permanent));
  assert.deepEqual(permanent,[]);
  for(const bad of [{sha:prev},{parents:[]},{parents:[{},{}]},{tree:{sha:prev}},{message:"bad",tree:null}])
    await assert.rejects(run((u,v,n)=>n===2?{...release,...bad}:v));
  await assert.rejects(run((u,v,n)=>n===4?{...ref,object:{type:"commit",sha:prev}}:v));
  await assert.rejects(run((u,v,n)=>n===3?{...acquire,message:"other"}:v));
  await assert.rejects(run((u,v)=>u.includes("/commits/")?{}:v));
})().catch(e=>{ console.error(e); process.exitCode=1; });
