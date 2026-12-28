// Local GitHub fixtures, real Python transition policy. No credentials or network.
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const {randomUUID:id} = require("node:crypto");
const close = require("../scripts/close_coordinator.js");
const read = require("../scripts/read_coordinator_lock.js");
const repo = "bentlema/bible-visual-guide-publisher";
const tree = "31d775942546ff230307513f5f0cb33546018d99";
const sha = n => n.toString(16).padStart(40, "0");
const clone = obj => JSON.parse(JSON.stringify(obj));
function propose(bundle, action) {
  const py = "import json,sys,run_lock; print(json.dumps(run_lock.propose(json.load(sys.stdin),sys.argv[1])))";
  return JSON.parse(execFileSync(process.argv[2] || "python3", ["-B", "-c", py, action], {
    cwd: __dirname + "/../scripts", input: JSON.stringify(bundle), stdio: ["pipe","pipe","pipe"]
  }));
}
function fixture(busy = true) {
  const run = {id:id(), recorded_status:"in_progress", completed_at:null,
    scheduled_for:"2026-12-28T15:18:26Z", started_at:"2026-12-28T14:54:44Z"};
  const task = {id:"6b19dc5206308190830b9d8105f9201a", is_enabled:true,
    run_details:{run_history:{runs:[run]}}};
  const mains = {guide:sha(10), publisher:sha(11)};
  const proof = {...mains, history_complete:true, checkpoints_verified:true,
    unresolved:[], active_jobs:[], divergent_stages:[]};
  const owner = {run_id:run.id, token:id()};
  const state = {head:{sha:sha(1), parents:[{sha:sha(0)}], tree:{sha:tree},
    message:"000003 release " + id()}, creates:0, updates:0, actions:[], proof};
  function child({parent_sha, tree_sha, message}, n) {
    return {sha:sha(n), tree:{sha:tree_sha}, parents:[{sha:parent_sha}], message,
      lineage:[{...state.head, lineage:undefined}, ...(state.head.lineage || [])]};
  }
  for (const action of busy ? ["acquire","begin"] : ["acquire"]) {
    const p = propose({...owner, task, ...mains, commit:state.head, now:"2026-12-28T14:56:00Z",
      phase:"metadata", transaction:"handoff"}, action);
    state.head = child(p, action === "acquire" ? 2 : 3);
    owner.owned_sha = state.head.sha;
  }
  const io = {
    read:async () => clone(state.head), propose,
    context:async (action, commit) => {
      state.actions.push(action);
      return {task, ...mains, now:"2026-12-28T15:15:00Z", proof:action === "idle" ? state.proof : undefined};
    },
    create:async args => {
      assert.equal(args.repository_full_name, repo);
      assert.equal(args.parent_sha, state.head.sha);
      assert.equal(args.tree_sha, tree);
      state.candidate = child(args, 3 + ++state.creates);
      return {structuredContent:{sha:state.candidate.sha}};
    },
    update:async args => {
      ++state.updates;
      assert.deepEqual(args, {repository_full_name:repo, branch_name:"coordination/000003",
        sha:state.candidate.sha, expected_sha:state.head.sha, force:false});
      state.head = state.candidate;
      return {structuredContent:{success:true}};
    }
  };
  return {owner, io, state, run, go:() => close(owner, io)};
}

(async () => {
  // Exercise the actual reader and proposal code across a later scheduler start,
  // including two independent reads back to the same paired legacy boundary.
  for (const mode of ["ok","wrong-slot","unpaired","wrong-clock","late-acquisition"]) {
    const x = fixture();
    const legacy = x.state.head.lineage[1];
    const acq = {sha:sha(0), tree:{sha:tree}, parents:[{sha:sha(90)}],
      message:legacy.message.replace(" release ", " acquire ")};
    if (mode === "unpaired") acq.message += " ";
    x.run.started_at = "2026-12-28T15:18:40.104533Z";
    if (mode === "wrong-slot") x.run.scheduled_for = "2026-12-28T15:19:26Z";
    const context = x.io.context;
    x.io.context = async (...args) => ({...await context(...args), now:"2026-12-28T15:19:01Z"});
    let traces = 0;
    x.io.read = full => read(async ({url}) => {
      const head = x.state.head;
      let data = {ref:"refs/heads/coordination/000003", object:{sha:head.sha, type:"commit"}};
      if (url.includes("git/commits/")) {
        data = clone([head, ...head.lineage, acq].find(entry => url.endsWith(entry.sha)));
        if (data.sha === sha(2)) {
          ++traces;
          data.committer = {date:mode === "late-acquisition" ?
              "2026-12-28T15:18:50Z" : "2026-12-28T14:56:01Z"};
          if (mode === "wrong-clock") data.message = data.message.replace("14:54:44","14:54:45");
        }
      }
      return {structuredContent:{content:JSON.stringify(data)}};
    }, undefined, full);
    if (mode === "ok") {
      await x.go();
      assert.equal(traces, 2);
      const final = JSON.parse(x.state.head.message.slice(10));
      assert.equal(final.deadline, "2026-12-28T15:21:44+00:00");
      assert.equal(final.state, "released");
    } else {
      await assert.rejects(x.go());
      assert.equal(x.state.creates, 0);
    }
  }
  for (const lost of [false,true]) {
    const {go, io, state} = fixture();
    const send = io.update;
    if (lost) io.update = async args => { await send(args); throw Error("timeout"); };
    assert.deepEqual(await go(), {idle_sha:sha(4), released_sha:sha(5)});
    assert.deepEqual(state.actions, ["idle","release"]);
    assert.equal(state.creates, 2);
    assert.equal(state.updates, 2);
  }
  const early = fixture(false);
  assert.deepEqual(await early.go(), {idle_sha:sha(2), released_sha:sha(4)});
  assert.deepEqual(early.state.actions, ["release"]);
  for (const change of [
    x => x.owner.owned_sha = sha(30), x => x.owner.token = id(), x => x.owner.run_id = id(),
    x => delete x.state.proof, x => x.state.proof.unresolved.push("ticket")
  ]) {
    const x = fixture();
    change(x);
    await assert.rejects(x.go());
    assert.equal(x.state.creates, 0);
  }
  const retry = fixture();
  const context = retry.io.context;
  retry.io.context = async (...a) => ({...await context(...a), guide:a[0] === "release" ? sha(99) : sha(10)});
  await assert.rejects(retry.go());
  assert.equal(retry.state.updates, 1);
  retry.io.context = context;
  await assert.rejects(retry.go(), /fence/);
  retry.owner.owned_sha = retry.state.head.sha; // Explicitly confirmed idle in same execution.
  assert.deepEqual(await retry.go(), {idle_sha:sha(4), released_sha:sha(5)});
  assert.deepEqual(retry.state.actions, ["idle","release","release"]);
  for (const mode of ["lost-create","competing-parent","lost-update","conflict","wrong-head","tree","parents","message"]) {
    const {io, state, go} = fixture();
    const create = io.create, update = io.update;
    io.create = async args => {
      const r = await create(args);
      if (mode === "lost-create") throw Error("timeout");
      if (mode === "competing-parent") state.head.sha = sha(99);
      return r;
    };
    io.update = async args => {
      if (mode === "lost-update") { ++state.updates; throw Error("timeout"); }
      await update(args);
      if (mode === "conflict") return {structuredContent:{success:false}};
      if (mode === "wrong-head") state.head.sha = sha(99);
      if (mode === "tree") state.head.tree.sha = sha(99);
      if (mode === "parents") state.head.parents.push({sha:sha(99)});
      if (mode === "message") state.head.message += " ";
    };
    await assert.rejects(go());
    assert.equal(state.creates, 1);
    assert.equal(state.updates, ["lost-create","competing-parent"].includes(mode) ? 0 : 1);
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
