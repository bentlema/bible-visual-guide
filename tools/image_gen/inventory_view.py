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
footer{overflow-wrap:anywhere;margin-top:24px}header{align-items:end;margin-bottom:16px}header h1{margin-top:5px}
.sub,header aside{font-size:14px;color:var(--muted)}.count{font-weight:650;font-variant-numeric:tabular-nums}
.summary{justify-content:start;column-gap:28px;padding:12px 0;border-block:1px solid #cec9bc;font-size:14px}
.filters{display:grid;grid-template-columns:minmax(0,2fr) repeat(3,minmax(0,1.2fr)) auto;gap:14px;margin:18px 0;align-items:end}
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
.kin{display:block;background:transparent;color:#285876;font-size:15px;text-align:left;padding:7px 0;border:0;text-decoration:underline;text-underline-offset:3px}
.copy{margin:0 14px 14px;font-size:14px;min-height:34px}
details{margin-top:14px;border:1px solid var(--line);border-radius:4px;background:#faf8f3}
summary{font-weight:600;padding:10px 13px}details p{padding:4px 14px 14px}.draft{border-top:3px double #b4c6cc}
@media(max-width:760px){
  main{padding-top:15px}.filters{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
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
<label>Book<select id="book"><option value="">All books</option></select></label>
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
// Project display choices without mutating historical rows or draft bindings.
const people = catalog.characters.map(p=>{
  const choices=Object.values(p.preferred_portraits||{});
  const revisions=p.approved_revisions||[];
  if(!revisions.length) return p;
  const all=[...revisions,...p.portraits];
  const current=all.find(v=>choices.includes(v.asset_id) && v.decision==='approved');
  return {...p,portraits:all,current,state:current?'approved':p.state};
});
const rows = people.concat(catalog.questions||[]).sort((a,b)=>a.name.localeCompare(b.name,'en') || a.id.localeCompare(b.id));
const book = p => p.state==='question'?p.lookup_books[0]:p.id.split('/')[0];
const title = s => (s||'Unknown').replace(/[-_]/g,' ').replace(/\b[a-z]/g,c=>c.toUpperCase());
const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f'’]/g,'').replace(/[-_/]+/g,' ');
const count = (n,s) => n.toLocaleString('en')+' '+s+(n===1?'':'s');
function add(parent,tag,text='',cls=''){
  const el=document.createElement(tag);
  el.textContent=text; el.className=cls; parent.append(el); return el;
}
function badge(el,value){
  const color=['owner-review-only','question','held','hold','escalated','escalate','revise'].includes(value)?'attention':
    ['approved','approve'].includes(value)?'ok':'';
  add(el,'span',title(value || 'Unknown'),'badge '+color);
}
function field(el,label,text){
  add(el,'div',label,'label'); add(el,'p',text || 'Unknown');
}
function prompt(el,label,text,open=false){
  const pane=add(el,'details'); pane.open=open;
  add(pane,'summary',label);
  const body=add(pane,'p',text || 'Unknown');
  if(catalog.books && text){
    const copy=add(pane,'button','Copy prompt','copy');
    copy.onclick=async()=>{
      try{
        await navigator.clipboard.writeText(text);
        copy.textContent='Copied';
      }catch{
        const selection=window.getSelection();
        selection.selectAllChildren(body);
        copy.textContent='Selected · use Copy';
      }
    };
  }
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
  if(p.anchors?.length){
    const note=add(el,'details');
    add(note,'summary',(p.passage?'KJV · ':'')+p.anchors[0]+(p.anchors.length>1?'  +'+(p.anchors.length-1):''));
    if(p.passage) add(note,'p',p.passage);
    if(p.anchors.length>1) add(note,'p',p.anchors.slice(1).join(' · '),'sub');
    if(p.context_note) add(note,'p',p.context_note);
    if(p.index_key) add(note,'p','Index key · '+p.index_key,'sub');
    if(p.state==='question') note.open=true;
  }
  if(p.registry_anchors?.length){
    const prior=add(el,'details');
    add(prior,'summary','Earlier register · '+count(p.registry_anchors.length,'verse'));
    add(prior,'p',p.registry_anchors.join(' · '));
    add(prior,'p','Includes contextual mentions such as place names and descendants. Check the passage before depicting a person.','sub');
  }
  if(p.state==='question'){
    field(el,'Open question',p.reason);
    add(el,'p','No portrait or rendering permission follows from this entry.','sub');
    return;
  }
  if(p.role && p.role!=='returning') add(el,'p',({named:'Named person',unnamed:'Unnamed individual',parable:'Teaching or parable role'})[p.role],'sub');
  if(p.state==='owner-review-only') field(el,'Personal review',p.frontal.note);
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
    if(v.manifest_sha256){
      const section=add(el,'section'), line=add(section,'div','','row');
      add(line,'h3',[title(v.stage),v.slot,v.version].join(' · '));
      badge(line,v.decision);
      if(Object.values(p.preferred_portraits).includes(v.asset_id)) add(section,'p','Current portrait · Owner approved');
      field(section,'View',v.angle+' · '+v.gaze);
      add(section,'code',v.asset_id,'sub');
      const meta=add(section,'details'); add(meta,'summary','Image and approval checksums');
      add(meta,'p','Image SHA-256 · '+v.sha256);
      add(meta,'p','Approval SHA-256 · '+v.manifest_sha256);
      continue;
    }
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
  add(draft,'h3',f?.scope==='earthly-ministry'?'Earthly ministry · frontal portrait':'Frontal reference brief');
  if(f){
    add(draft,'p',[title(f.stage),f.reference].filter(Boolean).join(' · '),'sub');
    if(Object.keys(f.parents).length){
      add(draft,'div','Family links in the brief','label');
      for(const [role,key] of Object.entries(f.parents)){
        const parent=people.find(r=>r.id===key);
        const stage=f.reference_stages?.[role], ref=f.family_references?.[role];
        const text=[title(role),parent?parent.name+' ('+parent.state+')':key,stage?title(stage):'',ref].filter(Boolean).join(' · ');
        if(!parent || !catalog.books){add(draft,'p',text); continue;}
        const link=add(draft,'button',text,'kin');
        link.onclick=()=>{
          for(const name of ['book','status','observed']) $(name).value='';
          $('query').value=key;
          filter();
          $('record').scrollIntoView({block:'start'});
        };
      }
    }
    if(f.editorial_note) field(draft,'Scripture and art direction',f.editorial_note);
    if(p.current && f.based_on) add(draft,'p','Historical brief · still pinned to '+f.based_on);
    if(!p.current && f.note && p.state!=='owner-review-only') add(draft,'p',f.note);
    prompt(draft,'Proposed prompt',f.prompt,true);
    for(const scene of p.scene_studies||[]){
      const more=add(el,'section','','draft');
      add(more,'h3',scene.title);
      add(more,'p','Scene proposal · Personal review · '+scene.anchors.join(' · '),'sub');
      field(more,'Scripture',scene.facts);
      field(more,'Art direction',scene.staging);
      prompt(more,'Proposed scene prompt',scene.prompt);
    }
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
  const verseQuery=catalog.books && /^([1-3] )?[a-z ]+ \d+:\d+$/i.test(terms.join(' '));
  const filterView=$('observed').value;
  const matches=rows.filter(p=>{
    const v=p.current||p.portraits.at(-1);
    const pose=!v?'missing':!v.angle||!v.gaze?'unknown':
      v.angle==='frontal' && v.gaze==='toward viewer'?'frontal':'other';
    if(['named','unnamed','parable','question','returning'].includes(filterView)){
      if(p.role!==filterView) return false;
    }else if(filterView && p.state==='question') return false;
    else if(filterView==='ages'){
      if(!p.later_frontal?.length) return false;
    }else if(filterView==='family'){
      if(!p.frontal?.family_question) return false;
    }else if(filterView && pose!==filterView) return false;
    const anchors=[...(p.anchors||[]),...(p.registry_anchors||[]),p.frontal?.reference,...(p.later_frontal||[]).map(f=>f.reference)].filter(Boolean);
    if(verseQuery && !anchors.some(a=>normalize(a)===terms.join(' '))) return false;
    const names=normalize([p.name,p.id,...p.aliases,...(p.scene_studies||[]).flatMap(s=>[s.title,s.scope]),...anchors].join(' '));
    const pick=$('book').value;
    const inBook=pick==='samuel-context'?(book(p)==='1-samuel'||p.samuel_occurrences):(!pick||book(p)===pick||p.lookup_books?.includes(pick)||(pick==='1-samuel'&&p.samuel_occurrences));
    return inBook && (!$('status').value||p.state===$('status').value)
      && terms.every(t=>names.includes(t));
  });
  const q=terms.join(' ');
  if(q){
    function rank(p){
      if(p.id===$('query').value) return -1;
      const labels=[p.name,p.id,...p.aliases].map(normalize);
      return labels.includes(q)?0:labels.some(l=>l.startsWith(q))?1:2;
    }
    matches.sort((a,b)=>rank(a)-rank(b));
  }
  $('results').textContent=count(matches.length,catalog.books?'record':'character');
  const list=$('people'); list.replaceChildren();
  selected=matches[0];
  let offset=0;
  function append(){
    const page=matches.slice(offset,catalog.books?offset+150:matches.length);
    offset+=page.length;
    for(const p of page){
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
    if(offset<matches.length){
      const more=add(list,'button','Show more · '+(matches.length-offset)+' remaining');
      more.onclick=()=>{const start=offset; more.remove(); append(); list.children[start]?.focus();};
    }
  }
  append();
  const current=list.querySelector('[aria-current]');
  list.scrollTop=current?current.offsetTop-list.firstElementChild.offsetTop:0;
  show(selected);
}
$('stamp').textContent='Production snapshot · '+catalog.as_of+(catalog.approval_source==='verified-s3'?' · S3 approvals synchronized':people.some(p=>p.current)?' · Offline approvals':'');
$('coverage').textContent='Through '+(catalog.through_book||'Ruth')+' · '+catalog.chapters_reviewed+'/929 OT chapters · ';
if(catalog.books){
  document.title='Bible portrait prompts · Visual Bible Guide';
  document.querySelector('h1').textContent='Bible portrait prompts';
  $('query').placeholder='Name, alias, ID or indexed verse';
  $('coverage').textContent='Drafts through '+catalog.draft_through+' · Reviewed register through '+catalog.through_book+'. Book filters include selected references. ';
  for(const b of catalog.books) $('book').add(new Option(b.name,b.slug));
  for(const [key,label] of Object.entries({named:'New named people',unnamed:'New unnamed people',parable:'Teaching roles',returning:'Returning people',question:'Open questions'})){
    $('observed').add(new Option(label,key));
  }
  const personal=people.filter(p=>p.state==='owner-review-only');
  if(personal.length){
    const button=add($('stats'),'button','Personal review · '+personal.map(p=>p.name).join(', '),'kin');
    button.onclick=()=>{
      for(const key of ['query','book','observed']) $(key).value='';
      $('status').value='owner-review-only';
      filter();
      $('record').scrollIntoView({block:'start'});
    };
  }
  add(document.querySelector('main'),'footer',catalog.attribution,'sub');
}else if(catalog.through_book==='1 Samuel') $('book').add(new Option('1 Samuel · all','samuel-context'));
const states=[...new Set(rows.map(p=>p.state))].sort();
if(!catalog.books) for(const b of new Set(rows.map(book).sort())) $('book').add(new Option(title(b)+' · first',b));
for(const state of states) $('status').add(new Option(title(state)+' ('+rows.filter(p=>p.state===state).length+')',state));
for(const s of [(catalog.questions?people.length.toLocaleString('en')+' characters and roles':count(people.length,'character')),count(people.reduce((n,p)=>n+p.portraits.length,0),'portrait version'),
  count(people.filter(p=>p.frontal).length,'primary brief'),people.reduce((n,p)=>n+(p.later_frontal||[]).length,0)+' additional age studies',people.filter(p=>p.state==='held').length+' held',
  people.filter(p=>p.state==='escalated').length+' escalated']) add($('stats'),'span',s,'count');
if(catalog.questions) add($('stats'),'span',count(catalog.questions.length,'open question'),'count');
for(const key of ['query','book','status','observed']) $(key).oninput=filter;
$('reset').onclick=()=>{for(const key of ['query','book','status','observed']) $(key).value=''; selected=null; filter(); $('query').focus();};
filter();
})();
"""
