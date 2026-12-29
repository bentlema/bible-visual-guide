// Synthetic connector and policy boundary. No Git, scheduler or GitHub access.
const assert = require("node:assert/strict");
const finish = require("../scripts/finish_rosters.js");
const repo = "bentlema/bible-visual-guide-publisher";
const tree = "31d775942546ff230307513f5f0cb33546018d99";
const sha = n => n.toString(16).padStart(40, "0");
const clone = x => JSON.parse(JSON.stringify(x));
const encode = s => "000003 v3 " + JSON.stringify(s);
const decode = m => JSON.parse(m.slice(10));
const actions = ["promote", "idle", "release"];

function fixture(action, heartbeat = false) {
  const promote = action === "promote";
  const release = action === "release";
  const terminal = {id:"deadbeef-owner", recorded_status:"completed", started_at:"01:11:44"};
  const live = {id:"successor", recorded_status:"in_progress", started_at:"01:54:44"};
  const task = {is_enabled:true, run_details:{run_history:{runs:[live, terminal]}}};
  const prior = {task:"000003", run:terminal.id, slot:"01:18", started:"00:54:43",
    deadline:"01:21:43", token:"old-owner", phase:"metadata", transaction:"joshua-two-rosters-deadbeef",
    state:"busy", closing:false, parent:sha(1), guide:sha(10), publisher:sha(11)};
  const guide = sha(12), candidate = sha(13), publisher = promote ? prior.publisher : candidate;
  const idle = {...prior, state:"idle", closing:true, parent:sha(2), guide, publisher:candidate};
  const commit = (s,n) => ({sha:sha(n), tree:{sha:tree}, message:encode(s), parents:[{sha:s.parent}]});
  const busy = commit(heartbeat ? {...prior, guide, publisher} : prior,2);
  const ancestors = heartbeat ? [commit({...prior,parent:sha(0)},1)] : [];
  const tip = release ? {...commit(idle,3), lineage:[busy,...ancestors]} : {...busy, lineage:ancestors};
  const entry = {run_id:live.id, entry_start:live.started_at, terminal_row:terminal,
    transaction:prior.transaction, guide, publisher, candidate, busy_sha:busy.sha, expected_lock:tip.sha};
  const source = {transaction:entry.transaction, guideBase:prior.guide, publisherBase:prior.publisher,
    guideHead:guide, publisherHead:publisher};
  const report = {...source, candidate, landed:!promote};
  const context = {guide, publisher, task, proof:{unresolved:[], active_jobs:[]}};
  const checkpoint = release ? {...idle, state:"released", phase:"closeout", transaction:"none",
    parent:tip.sha} : idle;
  const message = encode({...checkpoint, heartbeat:1});
  const expected = {repository_full_name:repo, force:false,
    branch_name:promote ? "main" : "coordination/000003",
    expected_sha:promote ? prior.publisher : tip.sha, sha:promote ? candidate : sha(4)};
  const success = promote ? {publisher:candidate, expected_lock:tip.sha, wait_for_guard:true}
    : {expected_lock:sha(4), state:checkpoint.state};
  const state = {head:clone(tip), main:publisher, reads:[], audits:0, contexts:0,
    proposals:0, creates:[], updates:[], lookups:[]};
  const io = {
    read:async full => {
      state.reads.push(full);
      if (state.missing) throw Error("missing ref");
      return clone(state.head);
    },
    audit:async (get, args) => {
      state.audits++;
      assert.equal(get, io.get);
      assert.deepEqual(args, source);
      return clone(report);
    },
    context:async audit => {
      state.contexts++;
      assert.deepEqual(audit, report);
      return clone(context);
    },
    propose:async bundle => {
      // The transition policy must see fresh scheduler and reconciliation data
      // at each fence. Reject anything other than the original live context.
      state.proposals++;
      assert.deepEqual(bundle, {...entry, action, ...context, audit:report, commit:tip});
      return promote ? {branch_name:"main", force:false, expected_sha:prior.publisher, sha:candidate}
        : {parent_sha:tip.sha, tree_sha:tree, message:encode({...checkpoint, heartbeat:state.proposals})};
    },
    create:async args => {
      state.creates.push(clone(args));
      return {structuredContent:{sha:sha(4)}};
    },
    update:async args => {
      // Compare captured arguments outside the callback. finish catches throws here.
      state.updates.push(clone(args));
      if (promote) state.main = args.sha;
      else state.head = {...commit({...checkpoint, heartbeat:1},4), lineage:[tip]};
      return {structuredContent:{success:true}};
    },
    get:async args => {
      state.lookups.push(clone(args));
      if (state.missing) throw Error("missing ref");
      const ref = {ref:"refs/heads/main", object:{sha:state.main, type:"commit"}};
      if (state.wrongRef) ref.ref = "refs/heads/stage";
      if (state.wrongType) ref.object.type = "tag";
      return {isError:!!state.failed, structuredContent:{content:JSON.stringify(ref)}};
    }
  };
  const input = clone(entry);
  function mutations(creates, updates) {
    assert.deepEqual(state.creates, creates ? [{repository_full_name:repo, parent_sha:tip.sha,
      tree_sha:tree, message}] : []);
    assert.deepEqual(state.updates, updates ? [expected] : []);
  }
  return {state, io, input, success, mutations, go:() => finish(input, action, io)};
}

(async () => {
  for (const action of actions) {
    const promote = action === "promote";
    // A heartbeat may carry advanced mains. Audit against the earlier busy
    // transaction's initial heads, while fencing on the newest lock commit.
    const advanced = fixture(action,true);
    assert.deepEqual(await advanced.go(), advanced.success);
    advanced.mutations(!promote,true);
    // A lost response can be resolved only by the exact intended readback.
    for (const result of ["ok","threw","empty","denied","error","not-applied","unknown"]) {
      const {go, io, state, success, mutations} = fixture(action);
      const update = io.update;
      io.update = async args => {
        if (["not-applied","unknown"].includes(result)) {
          state.updates.push(clone(args));
          if (result === "unknown") throw Error("lost CAS");
          return {structuredContent:{success:true}};
        }
        const reply = await update(args);
        if (result === "threw") throw Error("lost CAS");
        if (result === "empty") return;
        if (result === "denied") return {structuredContent:{success:false}};
        if (result === "error") return {isError:true};
        return reply;
      };
      if (["ok","threw","empty"].includes(result)) assert.deepEqual(await go(), success);
      else await assert.rejects(go(), /Contradictory|Unconfirmed/);
      mutations(!promote, true);
      assert.equal(state.audits, promote ? 1 : 2);
      assert.equal(state.contexts, state.audits);
      assert.equal(state.proposals, state.audits);
      assert.deepEqual(state.lookups, promote ?
        [{url:"https://api.github.com/repos/"+repo+"/git/ref/heads/main"}] : []);
      if (!promote) assert.deepEqual(state.reads, [true,false,false,true]);
    }
    for (const change of [
      x => x.input.expected_lock = sha(97), x => x.input.busy_sha = sha(97),
      x => x.input.run_id = x.input.terminal_row.id, x => x.input.transaction = "other",
      x => x.state.head.tree.sha = sha(97), x => x.state.head.parents.push({sha:sha(97)}),
      x => x.state.head.message = "000003 release invalid"
    ]) {
      const x = fixture(action);
      change(x);
      await assert.rejects(x.go());
      x.mutations(false,false);
    }
    // Changes either before the first write or while the detached commit is
    // being made must never reach the ref. No stale proof across fences.
    for (const second of promote ? [false] : [false,true]) {
      for (const [name, mutate] of [
        ["audit", r => r.candidate = sha(90)], ["audit", r => r.landed = !r.landed],
        ["context", c => c.guide = sha(91)], ["context", c => c.publisher = sha(92)],
        ["context", c => c.task.run_details.run_history.runs[0].started_at = "02:02:00"],
        ["context", c => c.proof.active_jobs.push("queued")],
        ["propose", (_,x) => x.state.head.sha = sha(93)],
        ["propose", (_,x) => x.state.head.message += " "],
        ["propose", (_,x) => x.state.head.tree.sha = sha(93)],
        ["propose", (_,x) => x.state.head.parents[0].sha = sha(93)]
      ]) {
        const x = fixture(action);
        const original = x.io[name];
        x.io[name] = async (...args) => {
          const value = await original(...args);
          if (!!x.state.creates.length === second) mutate(value,x);
          return value;
        };
        await assert.rejects(x.go());
        x.mutations(second,false);
      }
    }
    for (const key of promote ? ["branch_name","force","expected_sha","sha"] :
        ["tree_sha","parent_sha","message","token","deadline","started","state","closing"]) {
      const x = fixture(action);
      const propose = x.io.propose;
      x.io.propose = async bundle => {
        const p = await propose(bundle);
        if (Object.hasOwn(p,key)) p[key] = key === "force" ? true : sha(94);
        else p.message = encode({...decode(p.message), [key]:"changed"});
        return p;
      };
      await assert.rejects(x.go());
      x.mutations(false,false);
    }
    for (const corrupt of promote ? [
      x => x.state.head.sha = sha(95), x => x.state.main = sha(95),
      x => x.state.head.tree.sha = sha(95), x => x.state.head.message += " ",
      x => x.state.head.parents[0].sha = sha(95),
      x => x.state.wrongRef = true, x => x.state.wrongType = true, x => x.state.failed = true,
      x => x.state.missing = true
    ] : [
      x => x.state.head.sha = sha(95), x => x.state.head.tree.sha = sha(95),
      x => x.state.head.parents[0].sha = sha(95), x => x.state.head.message += " ",
      x => x.state.missing = true
    ]) {
      const x = fixture(action);
      const update = x.io.update;
      x.io.update = async args => { await update(args); corrupt(x); throw Error("lost CAS"); };
      await assert.rejects(x.go());
      x.mutations(!promote,true);
    }
    if (promote) continue;
    for (const result of ["lost","malformed","same-parent","error","changed-plan"]) {
      const x = fixture(action);
      const create = x.io.create;
      const propose = x.io.propose;
      x.io.propose = async bundle => {
        const p = await propose(bundle);
        if (result === "changed-plan" && x.state.creates.length)
          p.message = encode({...decode(p.message), unexpected:true});
        return p;
      };
      x.io.create = async args => {
        const reply = await create(args);
        if (result === "lost") throw Error("lost child");
        if (result === "malformed") return {};
        if (result === "same-parent") reply.structuredContent.sha = args.parent_sha;
        if (result === "error") reply.isError = true;
        return reply;
      };
      await assert.rejects(x.go(), result === "changed-plan" ? /Changed repair plan/ :
        {message:"Unconfirmed child. Do not retry"});
      x.mutations(true,false);
    }
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
