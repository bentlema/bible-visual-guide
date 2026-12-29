const assert = require("node:assert/strict");
const audit = require("../scripts/roster_stages.js");

const guide = "bentlema/bible-visual-guide", publisher = guide+"-publisher";
const api = "https://api.github.com/repos/";
const transaction = "joshua-two-rosters-00000000", branch = "media-stage/" + transaction;
const hash = n => n.toString(16).padStart(40,"0");
const guideBase = hash(1), publisherBase = hash(2), guideHead = hash(3), candidate = hash(4);
const trees = new Map([[guideBase,hash(201)],[publisherBase,hash(202)],
                       [guideHead,hash(203)],[candidate,hash(204)]]);
const treePath = commit => "git/trees/"+trees.get(commit)+"?recursive=1";
const commitTime = "2026-12-29T01:07:00Z";
const owner = {id:4292450,login:"bentlema"};
const ref = (name,sha) => ({ref:"refs/heads/"+name,object:{type:"commit",sha}});
const stages = "git/matching-refs/heads/media-stage/";
const release = "production/portraits/active-s3.json", reader = "releases/batch-reader.json";

// Emulate the authenticated GET connector. No GitHub or local Git access.
function fixture(n, landed) {
  const packets = Array.from({length:n}, (_,i)=>({
    scope:"20261229-joshua-test-"+i, release_sha256:String(i).repeat(64),
    members:Array.from({length:8},(_,k)=>["person-"+(8*i+k),"adult",1])
  }));
  const doc = {schema:1,purpose:"read-verified-originals",decision:"approved",packets};
  const publisherHead = landed ? candidate : publisherBase;
  const options = {transaction, guideBase, publisherBase, guideHead, publisherHead};
  const data = {}, hits = new Map();
  for (const repo of [guide,publisher]) {
    const priv = repo === publisher;
    const store = data[repo] = {};
    const base = priv ? publisherBase : guideBase, sha = priv ? candidate : guideHead;
    const path = priv ? reader : release;
    store["git/ref/heads/main"] = ref("main",priv ? publisherHead : guideHead);
    store[stages] = [ref(branch,sha),ref("media-stage/history",hash(10))];
    store["commits?sha="+base+"&per_page=100&page=1"] = [{sha:base},{sha:hash(10)}];
    store["contents/"+path+"?ref="+sha] = doc;
    const blob = (path,n) => ({path, mode:"100644", type:"blob", sha:hash(n)});
    store["git/commits/"+base] = {sha:base,tree:{sha:trees.get(base)}};
    store["commits/"+base] = {sha:base,commit:{tree:{sha:trees.get(base)}}};
    store[treePath(base)] = {sha:trees.get(base), truncated:false, tree:[blob(path,5),blob("unchanged",6)]};
    const additions = priv ? [] : packets.flatMap(({scope})=>[
      "docs/portrait-authorizations/"+scope+".json","docs/portrait-authorizations/"+scope+"-inputs.json",
      ...["batch-release","review","storage-plan"].map(x=>"production/portraits/"+scope+"/"+x+".json")
    ]);
    const changed = [blob(path,7), ...additions.map((name,i)=>blob(name,100+i))];
    store[treePath(sha)] = {sha:trees.get(sha), truncated:false, tree:[...changed,blob("unchanged",6)]};
    store["commits/"+sha] = {sha, parents:[{sha:base}], author:owner, committer:owner,
      commit:{tree:{sha:trees.get(sha)},committer:{date:commitTime}},
      files:changed.map((f,i)=>({filename:f.path,sha:f.sha,status:i?"added":"modified"}))};
    const repository = {id:priv?1505070437:1490200644, full_name:repo, private:priv, owner};
    const runs = [];
    function record(id, stage, validation, start) {
      const common = {head_branch:stage?branch:"main",head_sha:sha, run_attempt:1,
                      status:"completed",conclusion:"success"};
      const time = seconds=>"2026-12-29T01:07:"+seconds+"Z";
      const name = validation ? "Validate Visual Bible" : "Off-Git media boundary";
      runs.push({...common,name,id,repository,head_repository:repository,actor:owner,triggering_actor:owner,
        head_commit:{id:sha,tree_id:trees.get(sha)},event:"push",created_at:time(start),updated_at:time(start+5),
        workflow_id:validation?447268446:priv?462902579:462021473,
        path:".github/workflows/"+(validation?"validate":"off-git-media-guard")+".yml"});
      const names = validation ? ["Install portrait image decoders",
        "Rehearse historical retirement and validate legacy readers offline",
        "Report pending portrait reviews from final receipts"] : ["Guard regression tests",
        stage?"Check staged transaction against main even before activation":
        priv?"Validate all private publisher changes":"Check all new commits on main and pull requests"];
      const steps = names.map((name,i)=>({name,number:i+1,status:"completed",conclusion:"success"}));
      store["actions/runs/"+id+"/jobs"] = {total_count:1,jobs:[{...common,id:100+id,run_id:id,
        name:validation?"validate":"guard",workflow_name:name,steps}]};
    }
    record(priv?2:1,true,false,priv?11:10);
    if (!priv || landed) record(priv?5:3,false,false,priv?30:20);
    if (!priv) record(4,false,true,21);
    store["actions/runs?head_sha="+sha] = {total_count:runs.length,workflow_runs:runs};
    for (const s of ["requested","queued","in_progress","pending","waiting"])
      store["actions/runs?status="+s+"&per_page=1"] = {total_count:0,workflow_runs:[]};
  }
  async function run(mutate) {
    return audit(async request=>{
      assert.deepEqual(Object.keys(request),["url"]);
      const url = request.url;
      const repo = url.startsWith(api+publisher+"/") ? publisher : guide;
      assert(url.startsWith(api+repo+"/"));
      const path = url.slice((api+repo+"/").length);
      hits.set(url,(hits.get(url)||0)+1);
      const body = structuredClone(data[repo][path]);
      if (mutate) mutate(body,repo,path,hits.get(url));
      const content = path.startsWith("contents/") ? JSON.stringify(body,null,2)+"\n" : JSON.stringify(body);
      return {structuredContent:{content}};
    },options);
  }
  return {run, data, options, hits, doc};
}

(async ()=>{
  for (const n of [1,2,3]) for (const landed of [false,true]) {
    const {run,doc,options,hits} = fixture(n,landed);
    assert.deepEqual(await run(),{...options,guideCreated:commitTime,publisherCreated:commitTime,
      guideStageStarted:"2026-12-29T01:07:10Z",publisherStageStarted:"2026-12-29T01:07:11Z",
      guidePushed:"2026-12-29T01:07:21Z",
      candidate,landed,manifestBlob:hash(7),scopes:doc.packets.map(r=>r.scope),advisory_only:true,
      guideStageRun:1,publisherStageRun:2,guideGuardRun:3,guideValidationRun:4,publisherGuardRun:landed?5:null});
    for (const repo of [guide,publisher]) for (const name of ["git/ref/heads/main",stages])
      assert.equal(hits.get(api+repo+"/"+name),2);
    for (const [repo,base,head] of [[guide,guideBase,guideHead],[publisher,publisherBase,candidate]]) {
      for (const path of ["git/commits/"+base,"commits/"+head,treePath(base),treePath(head)])
        assert.equal(hits.get(api+repo+"/"+path),1);
      assert(!hits.has(api+repo+"/commits/"+base));
    }
  }
  const delayed = await fixture(2,false).run((r,repo,p)=>{
    if(repo===guide && p==="actions/runs?head_sha="+guideHead)
      r.workflow_runs[1].created_at="2026-12-29T01:07:23Z";
  });
  assert.equal(delayed.guidePushed,"2026-12-29T01:07:23Z");
  await assert.rejects(fixture(2,true).run((r,repo,p)=>{
    if(repo===guide && p==="actions/runs?head_sha="+guideHead)
      r.workflow_runs[0].created_at="2026-12-29T01:07:12Z";
  }),/preceded guide stage/);
  for (const n of [0,4]) await assert.rejects(fixture(n,false).run(),/release shape/);
  for (const mutate of [
    f=>f.options.guideBase="main", f=>f.options.transaction="../main", f=>f.options.publisherHead=hash(22),
    f=>f.doc.packets[1].members.pop(), f=>f.doc.packets[1].members[0][0]="person-0",
    f=>f.doc.packets[0].scope=f.doc.packets[1].scope, f=>f.doc.packets[0].release_sha256="short",
    f=>f.doc.decision="pending", f=>f.doc.packets[0].members[0][2]=2, f=>f.doc.extra=true
  ]) {
    const f = fixture(2,false);
    mutate(f);
    await assert.rejects(f.run());
  }
  for (const repo of [guide,publisher]) {
    const head = repo===guide?guideHead:candidate;
    const base = repo===guide?guideBase:publisherBase;
    const fallback = fixture(2,true);
    delete fallback.data[repo]["git/commits/"+base].tree;
    assert.equal((await fallback.run()).candidate,candidate);
    assert.equal(fallback.hits.get(api+repo+"/commits/"+base),1);
    for (const mutate of [r=>r.sha=head, r=>r.commit.tree.sha=hash(25), r=>delete r.commit.tree]) {
      const f = fixture(2,true);
      delete f.data[repo]["git/commits/"+base].sha;
      mutate(f.data[repo]["commits/"+base]);
      await assert.rejects(f.run(),/Unverified base tree/);
    }
    for (const [path,mutate] of [
      [stages,list=>list.shift()], [stages,list=>list.push(ref("media-stage/other",hash(32)))],
      [stages,list=>list[0].object.sha=hash(32)], [stages,list=>list.push(list[0])],
      ["contents/"+(repo===guide?release:reader)+"?ref="+head,d=>d.packets[0].members[0][0]="other"],
      ["git/commits/"+base,r=>r.sha=head],["git/commits/"+base,r=>r.tree.sha="main"],
      [treePath(base),r=>r.sha=base],[treePath(head),r=>r.sha=head],
      ...[r=>r.parents.push({sha:hash(32)}),r=>r.parents[0].sha=hash(32),r=>r.files.pop(),
        r=>r.commit.tree.sha=trees.get(base),r=>r.commit.tree.sha=head,r=>delete r.commit.tree,
        r=>r.author={...owner,id:10}, r=>r.commit.committer.date=undefined,r=>r.files[0].sha=hash(22),
        r=>r.files[0].status="added",r=>r.files[0].filename="unplanned"]
        .map(m=>["commits/"+head,m]),
      ...[t=>t.truncated=true,t=>t.tree[0].mode="100755",t=>t.tree.at(-1).sha=hash(22)]
        .map(m=>[treePath(head),m]),
      ...[r=>r.workflow_runs[0].actor={...owner,id:9},r=>r.workflow_runs[0].head_branch="main",
        r=>r.workflow_runs[0].run_attempt++,r=>r.workflow_runs[0].event="workflow_dispatch",
        r=>r.workflow_runs[0].updated_at="2026-12-29T01:07:19Z",r=>r.workflow_runs[0].conclusion="failure",
        r=>r.workflow_runs[0].status="queued",r=>r.workflow_runs.pop(),r=>r.total_count++]
        .map(m=>["actions/runs?head_sha="+head,m]),
      ...["requested","pending","in_progress","queued","waiting"]
        .map(s=>["actions/runs?status="+s+"&per_page=1",r=>r.total_count++])
    ]) {
      await assert.rejects(fixture(2,true).run((r,rp,p)=>{if(repo===rp&&path===p)mutate(r);}));
    }
    for (const path of [stages,"git/ref/heads/main"])
      await assert.rejects(fixture(2,true).run((r,rp,p,n)=>{
        if(repo===rp&&path===p&&n===2) (path===stages?r[1]:r).object.sha=hash(33);
      }),/changed|moved/);
  }
  for (const id of [1,2,3,4,5]) for (const mutate of [
    j=>j.run_id++,j=>j.steps.pop(),j=>j.steps.reverse(),j=>j.steps[1].conclusion="skipped"
  ]) await assert.rejects(fixture(2,true).run((r,_,p)=>{
    if(p==="actions/runs/"+id+"/jobs") mutate(r.jobs[0]);
  }),/job|step/);
  await assert.rejects(fixture(2,true).run((r,repo,p)=>{
    if(repo===publisher && p==="actions/runs?head_sha="+candidate)
      r.workflow_runs[1].created_at="2026-12-29T01:07:24Z";
  }),/preceded guide checks/);
  await assert.rejects(fixture(2,false).run(()=>{throw Error("SECRET");}),
                       {message:"Incomplete roster audit response for git"});
})().catch(e=>{console.error(e);process.exitCode=1;});
