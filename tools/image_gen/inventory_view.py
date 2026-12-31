"""Read-only local index of Guide characters, stored portraits and prospective briefs."""

import base64
import hashlib
import json


def html(catalog):
    """Keep the data inert even if a historical prompt contains markup."""
    data = json.dumps(
        catalog, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    )
    data = data.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    digest = base64.b64encode(hashlib.sha256(_SCRIPT.encode()).digest()).decode()
    return (
        _PAGE.replace("SCRIPT_HASH", digest)
        + data
        + "</script><script>"
        + _SCRIPT
        + "</script></body></html>\n"
    )


_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-SCRIPT_HASH'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Character image inventory · Visual Bible Guide</title>
<style>
*{box-sizing:border-box}
:root{--ink:#163651;--muted:#546471;--line:#dedacf;--accent:#985027;--paper:#fffdf8}
body{margin:0;background:#f4f1e9;color:var(--ink);font:16px/1.5 system-ui,sans-serif;border-top:5px solid var(--ink)}
main{max-width:1330px;margin:auto;padding:24px clamp(14px,3vw,44px) 36px}
h1,h2,h3,p{margin:0}h1,h2{font:normal clamp(28px,3.2vw,44px)/1.15 Georgia,serif;letter-spacing:-.025em}
h2{font-size:clamp(26px,2.4vw,35px);margin:8px 0}h3{font:normal 23px Georgia,serif}
.eyebrow,label,.label{font-size:12px;letter-spacing:.09em;font-weight:700;text-transform:uppercase;color:var(--accent)}
header,.row,.summary{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{align-items:end;margin-bottom:16px}header h1{margin-top:5px}
.sub,header aside{font-size:14px;color:var(--muted)}.count{font-weight:650;font-variant-numeric:tabular-nums}
.summary{justify-content:start;column-gap:28px;padding:12px 0;border-block:1px solid #cec9bc;font-size:14px}
.filters{display:grid;grid-template-columns:2fr 1fr 1fr 1.2fr auto;gap:14px;margin:18px 0;align-items:end}
input,select,button{border:1px solid #b2b7b5;color:var(--ink);background:var(--paper);font:inherit;border-radius:5px;padding:8px 12px;min-height:44px}
input,select{display:block;min-width:0;width:100%;font-size:16px;margin-top:4px;text-transform:none;letter-spacing:normal;font-weight:400}
button,summary{cursor:pointer}button:hover,summary:hover{background:#f2eee3}
:focus-visible{outline:3px solid #ba703b;outline-offset:-3px}
.layout{display:grid;grid-template-columns:minmax(280px,31%) 1fr;gap:20px;align-items:start}
nav,article{background:var(--paper);border:1px solid var(--line);min-width:0;border-radius:7px;overflow-wrap:anywhere}
nav{position:sticky;top:12px}#results{padding:11px 15px;font-size:14px;font-weight:600}
#people{max-height:min(68vh,820px);overflow:auto;border-top:1px solid var(--line)}
#people button{display:block;text-align:left;border:none;border-bottom:1px solid var(--line);width:100%;border-radius:0;padding:11px 15px}
#people button[aria-current]{background:#e1edf0;box-shadow:inset 4px 0 #285876}
#people .row{margin-top:3px;gap:4px}.badge{font:600 12px/1.5 system-ui;color:#315771;background:#e7eef1;border-radius:4px;padding:2px 7px}
.attention{background:#fae8d3;color:#863513}.ok{background:#e1efe6;color:#235841}
article{padding:clamp(16px,2.6vw,34px)}section{border-top:1px solid var(--line);margin-top:20px;padding-top:18px}
section p,details p{margin:4px 0 14px;white-space:pre-wrap}section p:last-child{margin-bottom:0}
section .row{margin-bottom:14px}.label{margin-top:14px}code{font-size:13px;overflow-wrap:anywhere}
details{margin-top:14px;border:1px solid var(--line);border-radius:4px;background:#faf8f3}
summary{font-weight:600;padding:10px 13px}details p{padding:4px 14px 14px}.draft{border-top:3px double #b4c6cc}
@media(max-width:760px){
  main{padding-top:15px}.filters{grid-template-columns:1fr 1fr;gap:9px}
  .filters label:first-child{grid-column:1/-1}.filters button{grid-column:1/-1;min-height:36px;padding:5px}
  .layout{display:block}nav{position:static;margin-bottom:12px}#people{max-height:24vh}
  .summary{gap:6px 16px}header aside{font-size:13px}#people button{padding:8px 13px}
}
</style></head><body><main>
<header><div><div class="eyebrow">Visual Bible Guide &nbsp; / &nbsp; Portraits</div><h1>Character image inventory</h1></div>
<aside><p id="stamp"></p><p>Read only · No rendering, approvals or publishing</p></aside></header>
<noscript>Open this file in a browser with JavaScript enabled to browse the local inventory.</noscript>
<div id="stats" class="summary"></div>
<p class="sub" style="margin-top:10px"><span id="coverage"></span>New briefs are proposals. A requested view may differ from the painting.</p>
<div class="filters">
<label>Find a person<input type="search" id="query" placeholder="Name, alias or identifier" autocomplete="off"></label>
<label>Book · first or all<select id="book"><option value="">All books</option></select></label>
<label>Status<select id="status"><option value="">All statuses</option></select></label>
<label>View or study<select id="observed">
<option value="">All records</option>
<option value="frontal">Front and direct</option>
<option value="other">Other or uncertain</option>
<option value="unknown">Unchecked paintings</option>
<option value="missing">No painting</option>
<option value="ages">Multiple age briefs</option>
<option value="family">Open family question</option>
</select></label>
<button id="reset" type="button">Clear filters</button>
</div>
<div class="layout"><nav aria-label="Character index"><div id="results" aria-live="polite"></div><div id="people"></div></nav>
<article id="record" aria-labelledby="name"></article></div>
</main><script type="application/json" id="catalog">"""


_SCRIPT = r"""(()=>{
'use strict';
const $ = id => document.getElementById(id);
const catalog = JSON.parse($('catalog').textContent);
const rows = catalog.characters.slice().sort((a,b)=>a.name.localeCompare(b.name,'en') || a.id.localeCompare(b.id));
const book = p => p.id.split('/')[0];
const title = s => (s||'Unknown').replace(/[-_]/g,' ').replace(/\b[a-z]/g,c=>c.toUpperCase());
const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f'’]/g,'').replace(/[-_/]+/g,' ');
const count = (n,s) => n.toLocaleString('en')+' '+s+(n===1?'':'s');
function add(parent,tag,text='',cls=''){
  const el=document.createElement(tag);
  el.textContent=text; el.className=cls; parent.append(el); return el;
}
function badge(el,value){
  const color=['held','hold','escalated','escalate','revise'].includes(value)?'attention':
    ['approved','approve'].includes(value)?'ok':'';
  add(el,'span',title(value || 'Unknown'),'badge '+color);
}
function field(el,label,text){
  add(el,'div',label,'label'); add(el,'p',text || 'Unknown');
}
function prompt(el,label,text,open=false){
  const pane=add(el,'details'); pane.open=open;
  add(pane,'summary',label); add(pane,'p',text || 'Unknown');
}
function show(p){
  const el=$('record'); el.replaceChildren();
  if(!p){
    add(el,'h2','No matching characters').id='name';
    add(el,'p','Change your search or clear the filters to show everyone.'); return;
  }
  const head=add(el,'div','','row');
  add(head,'span',title(book(p)),'eyebrow'); badge(head,p.state);
  add(el,'h2',p.name).id='name';
  if(p.aliases.length) add(el,'p','Also known as '+p.aliases.join(', '),'sub');
  add(el,'code',p.id,'sub');
  if(p.state==='held') add(el,'p','On hold. Preserve the existing versions and check the hold before reuse.');
  if(p.state==='escalated') add(el,'p','Owner review requested. Check the original painting and the reviewer’s findings.');
  const dependents=rows.filter(r=>r.state==='deferred' && Object.values(r.frontal?.parents||{}).includes(p.id));
  if(dependents.length) field(el,'Awaiting this likeness',dependents.map(r=>r.name).join(' · '));
  if(p.reason) field(el,'Reason',p.reason);
  if(p.samuel_occurrences){
    const occ=add(el,'details');add(occ,'summary','Returning in 1 Samuel');
    for(const o of p.samuel_occurrences) add(occ,'p',o.anchors.join(', ')+' · '+o.note);
  }
  if(!p.portraits.length) add(el,'p','No stored portrait in this snapshot.','sub');
  for(const v of p.portraits){
    const s=add(el,'section'), line=add(s,'div','','row');
    add(line,'h3',[title(v.stage),v.slot,v.version].filter(Boolean).join(' · ')); badge(line,v.decision);
    add(s,'p',[v.sheet,v.authority].filter(Boolean).join(' · '),'sub');
    field(s,'Requested view',v.view); field(s,'Intended appearance',v.description);
    field(s,'Observed in the painting',v.observation || 'Unknown · No observation recorded');
    if(v.observation_source) add(s,'p','Observation source · '+v.observation_source,'sub');
    prompt(s,'Historical prompt',v.prompt);
    add(s,'div','Provenance','label'); add(s,'p',v.provenance || 'Unknown','sub');
    const meta=add(s,'details'); add(meta,'summary','Identifiers and checksums');
    for(const [k,val] of Object.entries({'Asset':v.asset_id,'Source':v.source_id,'Prompt SHA-256':v.prompt_sha256,'Image SHA-256':v.sha256})){
      if(val) add(add(meta,'p'),'code',k+' · '+val);
    }
  }
  if(p.superseded_draft) prompt(el,'Previous brief · never submitted',p.superseded_draft);
  const draft=add(el,'section','','draft'), f=p.frontal;
  add(draft,'h3','Frontal reference brief');
  if(f){
    add(draft,'p',[title(f.stage),f.reference].filter(Boolean).join(' · '),'sub');
    if(Object.keys(f.parents).length){
      const family=Object.entries(f.parents).map(([role,key])=>{
        const parent=rows.find(r=>r.id===key);
        const stage=f.reference_stages?.[role];
        return title(role)+' · '+(parent?parent.name+' ('+parent.state+')':key)+(stage?' · '+title(stage):'');
      });
      field(draft,'Family links in the brief',family.join(' · '));
    }
    if(f.editorial_note) field(draft,'Scripture and art direction',f.editorial_note);
    if(f.note) add(draft,'p',f.note);
    prompt(draft,'Proposed prompt',f.prompt,true);
    for(const b of p.later_frontal||[]){
      const more=add(el,'section','','draft');
      add(more,'h3','Additional study · '+title(b.stage));
      add(more,'p',b.reference+' · Follows '+title(b.after_stage),'sub');
      field(more,'Scripture and art direction',b.editorial_note);
      add(more,'p',b.note);
      prompt(more,'Proposed prompt',b.prompt);
    }
  }else{
    add(draft,'p',p.state==='age-pending'?'Age selection pending.':'No frontal draft in this snapshot.','sub');
  }
}
let selected;
function filter(){
  const terms=normalize($('query').value).trim().split(/\s+/);
  const filterView=$('observed').value;
  const matches=rows.filter(p=>{
    const v=p.portraits.at(-1);
    const pose=!v?'missing':!v.angle||!v.gaze?'unknown':
      v.angle==='frontal' && v.gaze==='toward viewer'?'frontal':'other';
    if(filterView==='ages'){
      if(!p.later_frontal?.length) return false;
    }else if(filterView==='family'){
      if(!p.frontal?.family_question) return false;
    }else if(filterView && pose!==filterView) return false;
    const names=normalize([p.name,p.id,...p.aliases].join(' '));
    const pick=$('book').value;
    const inBook=pick==='samuel-context'?(book(p)==='1-samuel'||p.samuel_occurrences):(!pick||book(p)===pick);
    return inBook && (!$('status').value||p.state===$('status').value)
      && terms.every(t=>names.includes(t));
  });
  const q=terms.join(' ');
  if(q){
    function rank(p){
      const labels=[p.name,p.id,...p.aliases].map(normalize);
      return labels.includes(q)?0:labels.some(l=>l.startsWith(q))?1:2;
    }
    matches.sort((a,b)=>rank(a)-rank(b));
  }
  $('results').textContent=count(matches.length,'character');
  const list=$('people'); list.replaceChildren();
  selected=matches[0];
  for(const p of matches){
    const item=add(list,'button'); add(item,'strong',p.name);
    const line=add(item,'div','','row'); add(line,'span',title(book(p)),'sub'); badge(line,p.state);
    if(selected===p) item.setAttribute('aria-current','true');
    item.onclick=()=>{
      list.querySelector('[aria-current]')?.removeAttribute('aria-current');
      item.setAttribute('aria-current','true'); selected=p; show(p);
      if(matchMedia('(max-width:760px)').matches || $('record').getBoundingClientRect().top<0)
        $('record').scrollIntoView({block:'start'});
    };
  }
  const current=list.querySelector('[aria-current]');
  list.scrollTop=current?current.offsetTop-list.firstElementChild.offsetTop:0;
  show(selected);
}
$('stamp').textContent='Production snapshot · '+catalog.as_of;
$('coverage').textContent='Through '+(catalog.through_book||'Ruth')+' · '+catalog.chapters_reviewed+'/929 OT chapters · ';
if(catalog.through_book==='1 Samuel') $('book').add(new Option('1 Samuel · all','samuel-context'));
const states=[...new Set(rows.map(p=>p.state))].sort();
for(const b of new Set(rows.map(book).sort())) $('book').add(new Option(title(b)+' · first',b));
for(const state of states) $('status').add(new Option(title(state)+' ('+rows.filter(p=>p.state===state).length+')',state));
for(const s of [count(rows.length,'character'),count(rows.reduce((n,p)=>n+p.portraits.length,0),'portrait version'),
  count(rows.filter(p=>p.frontal).length,'primary brief'),rows.reduce((n,p)=>n+(p.later_frontal||[]).length,0)+' additional age studies',rows.filter(p=>p.state==='held').length+' held',
  rows.filter(p=>p.state==='escalated').length+' escalated']) add($('stats'),'span',s,'count');
for(const key of ['query','book','status','observed']) $(key).oninput=filter;
$('reset').onclick=()=>{for(const key of ['query','book','status','observed']) $(key).value=''; selected=null; filter(); $('query').focus();};
filter();
})();
"""
