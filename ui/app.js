'use strict';
const $ = s => document.querySelector(s), main = $('main'), dialog = $('dialog');
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const pages = ['Today','Reviews','Browse','Progress','Errors'];
const token = (/^#[a-f0-9]{48}$/.test(location.hash) ? location.hash.slice(1) : sessionStorage.getItem('session'));
if (token) sessionStorage.setItem('session', token);
history.replaceState(null, '', '/');
let data, page = 0, session, busy = false, filter = '', project = '', level = '';
const title = key => data.tasks[key].name;
const subject = key => data.subjects[data.paths[key][2]].name;
const due = () => data.reviews.filter(r=>r.due<=data.day);
function reviewRow(r) {
  if(r.source==='Curriculum') return row(r.key,'Curriculum · '+r.due);
  let path=r.source==='ROSE'?'#rose':'';
  if(r.source==='General'||r.source==='Retention'){
    if(r.due>data.day) return '<p>'+esc(r.source)+' · '+esc(r.label)+' · '+esc(r.due)+'</p>';
    path='#review/'+r.source+'/'+encodeURIComponent(r.key)+'/'+encodeURIComponent(r.due);
  }
  return '<p><a href="/foundation'+path+'">'+esc(r.source)+' · '+esc(r.label)+'</a> · '+esc(r.due)+'</p>';
}

function warn(message) {
  $('#notice').textContent = message;
  $('#notice').focus();
}
async function api(op, fields={}) {
  const response = await fetch('/api',{method:'POST',headers:{'X-Session':token,'Content-Type':'application/json'},
    body:JSON.stringify({op,day:data?.day,...fields})});
  if (response.status===403) throw Error('Open the private link printed by study.py.');
  const result = await response.json();
  if (!response.ok) throw Error(result.error);
  return result;
}
async function run(fn) {
  if (busy) return;
  $('#notice').textContent='';
  busy = true;
  try { await fn(); } catch(e) { warn(e.message); } finally { busy=false; }
}
$('nav').innerHTML = pages.map((p,i)=>'<button data-page="'+i+'">'+p+' <kbd>'+(i+1)+'</kbd></button>').join('');
const shortcuts=$('#shortcuts');
shortcuts.checked=sessionStorage.getItem('shortcuts')!=='off';
shortcuts.onchange=()=>sessionStorage.setItem('shortcuts',shortcuts.checked?'on':'off');
$('#help').onclick = ()=>dialog.showModal();
$('.skip').onclick=e=>{e.preventDefault();main.focus()};
const art = '<svg viewBox="0 0 460 230" preserveAspectRatio="xMaxYMax slice" aria-hidden="true"><circle cx="328" cy="94" r="54" fill="#ffda8c"/><path d="M0 230L170 85 227 136 272 99 380 196 460 121V230" fill="#4d856d"/><path d="M0 230Q180 172 248 158T460 87V230" fill="#85b394"/><path d="M0 230Q135 124 253 190T460 140V230" fill="#286455"/><path d="M105 230Q200 214 295 178T460 153V230" fill="#174b40"/><path d="M237 230Q378 205 324 190T377 159Q268 176 306 193T186 230" fill="#f4d699"/></svg>';
function row(key, note='') {
  const task=data.tasks[key];
  return '<button class="row" data-start="'+esc(key)+'"><b>'+task.level+'</b><span>'+esc(task.name)+
    '<small>'+esc(subject(key))+' · '+esc(note || data.projects[task.project].name)+'</small></span><i aria-hidden="true">→</i></button>';
}
function leave() {
  if (session && !confirm('Discard this unsaved subject session?')) return false;
  session=null;
  return true;
}
function mountMap() {
  const {nodes,edges}=data.canvas;
  const names=new Map(nodes.map(n=>[n.id,n.text.split('\n')[0]]));
  const picker=$('#competency');
  for(const n of nodes) picker.add(new Option(names.get(n.id),n.id));
  const panel=$('#connections');
  function draw(id,focus) {
    picker.value=id;
    const node=nodes.find(n=>n.id===id);
    const mark=data.marks[id];
    const count=Object.values(data.history).filter(r=>r.skill===id).length;
    const checks=data.checkSkills.filter(u=>u.skill===id);
    const recorded=checks.filter(u=>data.general_progress.latest[u.id]).length;
    const status=id.startsWith('prep-') ? esc(node.text.split('\n').at(-1)) :
      count+' activities attempted · '+(mark?esc(mark.state+' '+data.mastery[mark.state].name):'No mastery judgement')+
      (checks.length?' · '+recorded+' of '+checks.length+' General checks recorded':'');
    const links=edges.filter(e=>e.fromNode===id||e.toNode===id).map(e=>{
      const incoming=e.toNode===id;
      const target=incoming?e.fromNode:e.toNode;
      const relation=e.label==='Suggested first'?(incoming?'Suggested first':'Practise next'):'Optional practice';
      return '<button class="row" data-node="'+esc(target)+'"><span><small>'+relation+'</small>'+
        esc(names.get(target))+'</span><i aria-hidden="true">'+(incoming?'←':'→')+'</i></button>';
    });
    panel.innerHTML='<div class="tip"><h3 tabindex="-1">'+esc(names.get(id))+'</h3><p>'+status+'</p></div>'+links.join('');
    if(focus) panel.querySelector('h3').focus();
  }
  picker.onchange=()=>draw(picker.value,false);
  panel.onclick=e=>{
    const button=e.target.closest('[data-node]');
    if(button) draw(button.dataset.node,true);
  };
  $('#canvasDownload').onclick=()=>{
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify(data.canvas)],{type:'application/json'}));
    a.download='CELS-General.canvas';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  };
  draw('k-addition',false);
}

function show(index, message='') {
  $('#notice').textContent='';
  document.title=pages[index]+' · CELS Study';
  page=index;
  document.querySelectorAll('nav [data-page]').forEach((b,i)=>i===page?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current'));
  const history=Object.values(data.history);
  const done=new Set(history.filter(r=>r.day===data.day).map(r=>r.subject)).size;
  const next=data.queue[0]?.[0];
  const header='<div class="line"><h1>'+pages[page]+'</h1><p class="muted">'+esc(data.day)+' · '+done+' / '+data.limit+' subjects <progress aria-label="Daily subjects" value="'+done+'" max="'+data.limit+'"></progress></p></div>';
  let body='';
  if (page===0) {
    body='<section class="hero">'+art+'<article><div class="label">'+(next?'Up next · '+data.tasks[next].level:'Daily plan')+'</div>'+
      (next?'<h2>'+esc(title(next))+'</h2><p>'+esc(subject(next))+' · '+esc(data.projects[data.tasks[next].project].name)+'</p><button data-start="'+next+'">Start session →</button>':'<h2>Curriculum plan complete</h2><p>Check Reviews for your next date.</p>')+
      '</article></section><div class="line"><h2>Study plan</h2><small>'+due().length+' due for review</small></div>'+
      data.queue.map(batch=>row(batch[0],(data.history[batch[0]]?'Review':'New')+(batch.length>1?' · '+batch.length+' exercises':''))).join('');
    if(!Object.keys(data.general_progress.latest).length){
      body='<section class="general-entry"><h2>General practice</h2>'+
        '<p>Choose literacy, numeracy or reasoning. Start at any level from L01 to L06. Try a question, use a hint or skip it.</p>'+
        '<a href="/foundation#general">Choose a General exercise</a>'+
        '<p>You can practise without saving. Only results you choose to save go into your local profile.</p></section>'+body;
    }
    if(due().length) body='<section><h2>Reviews due · '+due().length+'</h2>'+
      due().slice(0,3).map(reviewRow).join('')+'<button data-page="1">See all reviews</button></section>'+body;
  } else if (page===1) {
    const upcoming=data.reviews.filter(r=>r.due>data.day);
    body='<h2>Due now · '+due().length+'</h2>'+ (due().map(reviewRow).join('')||'<p>No reviews due today.</p>')+
      '<h2>Upcoming</h2>'+(upcoming.map(reviewRow).join('')||'<p>Complete a session to schedule a review.</p>');
  } else if (page===2) {
    body='<div class="tools"><label>Search curriculum<input id="search" type="search" aria-label="Search curriculum" placeholder="Search activities or subjects" value="'+esc(filter)+'"></label><label>Project<select id="project" aria-label="Project"><option value="">All projects</option>'+
      Object.entries(data.projects).map(([k,r])=>'<option value="'+k+'">'+esc(r.name)+'</option>').join('')+'</select></label><label>Level<select id="level" aria-label="Level"><option value="">All levels</option>'+
      [...new Set(Object.values(data.tasks).map(t=>t.level))].sort().map(l=>'<option>'+l+'</option>').join('')+'</select></label></div><p class="muted" id="count" role="status"></p><div id="results"></div>';
  } else if (page===3) {
    body='<p>'+history.length+' / '+Object.keys(data.tasks).length+' activities attempted · '+due().length+' reviews due</p>';
    const skills=[...new Set(history.map(r=>r.skill))].sort();
    if(!skills.length) body+='<p>Complete a session to see skill progress.</p>';
    for(const k of skills) {
      const mark=data.marks[k], state=mark?.state||'M0';
      const items=history.filter(r=>r.skill===k);
      body+='<details><summary>'+esc(data.skills[k].name)+' · '+state+' '+esc(data.mastery[state].name)+'</summary>'+
        items.map(r=>'<p>'+esc(title(r.activity))+' · '+esc(r.outcome)+' · review '+r.due+' · interval stage '+r.stage+'</p>').join('')+
        (mark?'<p>Evidence · '+esc(mark.evidence)+'</p>':'')+
        '<form data-skill="'+k+'"><label>Mastery<select name="state">'+Object.entries(data.mastery).map(([m,v])=>'<option value="'+m+'" '+(m===state?'selected':'')+'>'+m+' · '+esc(v.criterion)+'</option>').join('')+'</select></label><label>Evidence and rationale<textarea name="evidence" required></textarea></label><button class="primary">Record judgement</button></form></details>';
    }
  } else {
    body='<p>Assisted and failed attempts · newest first</p>'+ (data.errors.map(r=>'<details><summary>'+esc(title(r.activity))+' · '+r.day+' · '+esc(r.outcome)+'</summary><p>'+esc(r.prompt)+'</p><p>Response · '+esc(r.response)+'</p><p>Correction · '+esc(r.correction)+'</p><p>Criterion · '+esc(r.criterion)+'</p>'+row(r.activity,'Practise again')+'</details>').join('')||'<p>No curriculum corrections recorded yet.</p>');
  }
  const general=Object.values(data.general_progress.latest);
  if(general.length){
    const count=general.filter(r=>r.due<=data.day).length;
    const info=page===4 ? data.general_progress.errors.length+' saved corrections' :
      general.length+' checks recorded · '+count+' due for review';
    if(page!==2)body+='<section><h2>General practice</h2><p>'+info+'</p><a href="/foundation#general">Open General progress and error book</a></section>';
  }
  const roots=Object.values(data.rose_progress.latest);
  if(roots.length && page!==2){
    const count=roots.filter(r=>r.due<=data.day).length;
    const info=page===4 ? data.rose_progress.errors.length+' saved corrections' :
      roots.length+' roots recorded · '+count+' due for review';
    body+='<section><h2>ROSE English</h2><p>'+info+'</p><a href="/foundation#rose">Open ROSE reviews and error book</a></section>';
  }
  if(page===3 || page===4) {
    const foundations=data.reviews.filter(r=>r.source==='Foundation').length;
    const summary=page===3 ? new Set(history.map(r=>r.skill)).size+' curriculum skills practised · '+
      Object.keys(data.marks).length+' mastery judgements · '+foundations+' foundation cards · '+
      general.length+' General checks · '+roots.length+' ROSE roots' :
      data.errors.length+' curriculum corrections · '+data.general_progress.errors.length+
      ' General corrections · '+data.rose_progress.errors.length+' ROSE corrections';
    body='<section><h2>'+ (page===3?'Learning overview':'Error books')+'</h2><p>'+summary+
      '</p><a href="/foundation">Open foundation practice</a></section>'+body;
  }
  if(page===3) body='<section><h2>General competency map</h2>'+
    '<p>Proposed connections. All practice is optional. Choose a skill or follow a connection.</p>'+
    '<label for="competency">Map focus</label><select id="competency"></select>'+
    '<div id="connections" aria-live="polite" aria-atomic="true"></div>'+
    '<button id="canvasDownload">Download map for Think</button><p>Curriculum only. No learner records.</p></section>'+body;
  main.innerHTML=header+(message?'<p class="tip" role="status">'+esc(message)+'</p>':'')+body;
  if(page===3) mountMap();
  if(page===2) {
    $('#project').value=project; $('#level').value=level;
    $('#search').oninput=$('#level').onchange=$('#project').onchange=search;
    search();
  }
  main.focus(); window.scrollTo(0,0);
}
function search(){
  filter=$('#search').value; project=$('#project').value; level=$('#level').value;
  const keys=Object.keys(data.tasks).filter(k=>{
    const t=data.tasks[k];
    return (!project||project===t.project)&&(!level||level===t.level)&&
      [k,t.name,subject(k),t.prompt,data.skills[data.paths[k][3]].name].join(' ').toLowerCase().includes(filter.trim().toLowerCase());
  }).sort((a,b)=>data.tasks[a].level.localeCompare(data.tasks[b].level));
  $('#count').textContent=keys.length+' activities';
  $('#results').innerHTML=keys.map(k=>row(k)).join('');
}
function exercise(){
  const {batch,index,response}=session, key=batch[index], task=data.tasks[key];
  main.innerHTML='<div class="line"><h1>'+esc(task.name)+'</h1><button id="cancel">Leave session</button></div><section><p class="muted">'+esc(subject(key))+' · '+task.level+' · '+(index+1)+' of '+batch.length+'</p><p class="prompt" id="prompt">'+esc(task.prompt)+'</p><form id="practice">'+
    (!response?'<label for="answer">Your answer or work reference</label><textarea id="answer" aria-describedby="prompt" required></textarea><button class="primary">Check response</button>':
      '<p>Your response · '+esc(response)+'</p><div class="tip" id="criterion">Criterion · '+esc(task.criterion)+'</div><label for="outcome">How did you do?</label><select id="outcome" aria-describedby="criterion" required><option value="">Choose outcome</option><option value="independent">Independent</option><option value="assisted">Assisted</option><option value="failed">Failed</option></select><label for="note">Correction or help received (required unless independent)</label><textarea id="note"></textarea><button class="primary">'+(index+1===batch.length?'Save session':'Next exercise')+'</button>')+'</form></section>';
  $('#cancel').onclick=()=>{if(!busy&&leave())show(page)};
  if(response) $('#outcome').onchange=()=>$('#note').required=$('#outcome').value!=='independent';
  $('#answer, #outcome').focus();
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button');
  if(!b||busy||!data)return;
  if(b.dataset.page!==undefined && leave())show(+b.dataset.page);
  if(b.dataset.start)run(async()=>{
    const batch=await api('start',{key:b.dataset.start});
    session={batch,index:0,answers:{}}; exercise();
  });
});
document.addEventListener('submit',e=>{
  if(dialog.open)return;
  e.preventDefault();
  run(async()=>{
    if(e.target.dataset.skill){
      data=await api('assess',{skill:e.target.dataset.skill,...Object.fromEntries(new FormData(e.target))});
      show(3,'Judgement recorded.');return;
    }
    if(!session.response){
      const answer=$('#answer').value.trim();
      if(!answer)return warn('Enter your answer or a work reference.');
      session.response=answer; exercise();return;
    }
    const key=session.batch[session.index], outcome=$('#outcome').value, note=$('#note').value.trim();
    if(outcome!=='independent'&&!note)return warn('Add the correction or hint.');
    session.answers[key]=[session.response,outcome,note];
    if(session.index+1<session.batch.length){ session.index++;session.response='';exercise();return; }
    data=await api('save',{answers:session.answers});
    session=null;show(0,'Session saved. Next review for '+title(key)+' · '+data.history[key].due);
  });
});
document.addEventListener('keydown',e=>{
  if(e.repeat||e.isComposing||busy||dialog.open||!data)return;
  if(e.key==='Escape'&&session){e.preventDefault();if(leave())show(page);return;}
  if(e.ctrlKey&&e.key==='Enter'&&e.target.form){e.preventDefault();e.target.form.requestSubmit();return;}
  if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,textarea,select'))return;
  if(!shortcuts.checked)return;
  if(e.key==='?'){e.preventDefault();dialog.showModal();return;}
  if(session)return;
  if(e.key.toLowerCase()==='s'&&data.queue.length){show(0);$('.hero button').click();return;}
  if(/^[1-5]$/.test(e.key))show(Number(e.key)-1);
  if(e.key==='/'){e.preventDefault();show(2);$('#search').focus();}
});
window.onbeforeunload=e=>{if(session){e.preventDefault();e.returnValue=true;}};
run(async()=>{data=await api('state');show(0);});
