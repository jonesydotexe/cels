'use strict';
// Loaded only from the study server. No diagnostic responses leave the page
// unless the learner chooses the profile-specific save control.
(async function connectReviews(){
 const token=sessionStorage.getItem('session');
 const footer=document.querySelector('footer');
 footer.textContent='Session notes disappear on reload. Saved reviews stay in this local profile until removed. ';
 const link=document.createElement('a');
 link.href='/';link.textContent='Return to study';footer.append(link);
 const initialHome=home;
 show('FOUNDATIONS','Loading reviews…','');
 async function request(op,fields={}){
  const response=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Session':token},
   body:JSON.stringify({op,...fields})});
  if(!response.ok)throw Error('Unable to update reviews');
  return response.json();
 }
 try {
  const state=await request('foundation');
  const label=state.profile;
  const message=document.createElement('p');
  message.setAttribute('role','status');
  message.tabIndex=-1;
  message.className='note';
  const region=document.createElement('section');
  region.setAttribute('aria-label','Review status');
  region.append(message);panel.before(region);
  message.textContent='Local profile · '+label;
  // CELS-011. Only the public curriculum is read from the snapshot.
  // Only a deliberate save sends a diagnostic outcome.
  const units=state.general;
  const byId=new Map(units.map(u=>[u.id,u]));
  function textBlock(value,tag='p',parent=panel){
   const node=document.createElement(tag);
   node.textContent=value;parent.append(node);return node;
  }
  function screen(title){
   panel.replaceChildren();
   textBlock('GENERAL · PROPOSED','small');
   const h=textBlock(title,'h1');h.tabIndex=-1;h.focus();
  }
  function unitLabel(u){return u.level+' · '+u.title}
  function sessionTip(latest,saved){
   if(saved?.repeated||Object.values(latest).some(x=>x.due<=state.day))return saved;
   const seen=new Set();
   for(const entry of [...log].reverse()){
    const skill=items[entry.i][2];
    if(seen.has(skill))continue;
    seen.add(skill);
    if(!['Needs practice','Correct with a hint'].includes(entry.status))continue;
    const match=units.find(u=>u.skill===skill&&latest[u.id]?.outcome!=='independent');
    if(!match)continue;
    const prior=match.before.find(k=>byId.has(k)&&latest[k]?.outcome!=='independent');
    const unit=prior||match.id;
    return {unit,practice:!!latest[unit],reason:'From this check',
     why:items[entry.i][1]+' needed support in this session. '+(prior?'Try the earlier step first.':'Try a related exercise.')};
   }
   return saved;
  }
  function overview(){
   const {latest,errors}=state.progress;
   const suggestion=sessionTip(latest,state.progress.suggestion);
   const saved=Object.values(latest).sort((a,b)=>a.due.localeCompare(b.due));
   const due=saved.filter(x=>x.due<=state.day);
   textBlock(saved.length+' of '+units.length+' checks recorded · '+due.length+' due');
   if(suggestion){
    const u=byId.get(suggestion.unit);
    if(suggestion.why)textBlock(suggestion.why);
    button(suggestion.reason+' · '+unitLabel(u),()=>suggestion.practice?practice(u):diagnose(u),panel,true);
   }
   if(suggestion){
    button('Choose another exercise',()=>{
     const first=panel.querySelector('.answers button');
     if(first)first.focus();
    });
   }
   if(saved.length){
    textBlock('Progress and reviews','h2');
    for(const card of saved){
     const u=byId.get(card.unit);
     const box=textBlock('','details');
     textBlock(unitLabel(u)+' · '+card.outcome+' · Due '+card.due,'summary',box);
     textBlock('Recorded '+card.day+' · Review stage '+(card.stage+1)+' of 7','p',box);
     button(card.due<=state.day?'Review '+u.title:'Practise '+u.title,()=>diagnose(u),box);
     button('Remove history for '+u.title,()=>{
      if(confirm('Remove diagnostic results, errors and diagnostic review dates for '+u.title+' in '+label+'? Saved retention checks and existing backups will remain.'))updateGeneral(u);
     },box);
    }
   }
   if(errors.length){
    textBlock('General error book','h2');
    for(const entry of errors){
     const u=byId.get(entry.unit);
     const box=textBlock('','details');
     textBlock(u.title+' · '+entry.day+' · '+entry.outcome,'summary',box);
     textBlock(u.question,'p',box);
     textBlock('Correction · '+u.why,'p',box);
     button('Practise again · '+u.title,()=>practice(u),box);
    }
   }
  }
  async function updateGeneral(u,outcome){
   if(busy)return;
   busy=true;
   const controls=[...panel.querySelectorAll('button:not(:disabled)')];
   controls.forEach(b=>b.disabled=true);
   try{
    state.progress=await request(outcome?'general-save':'general-remove',{
     day:state.day,unit:u.id,previous:state.progress.latest[u.id]??null,consent:true,outcome
    });
    if(outcome){
     message.textContent='Saved in '+label+' · Due '+state.progress.latest[u.id].due;
     by('save-general').remove();
     message.focus();
    }else{
     message.textContent='Removed '+u.title+' from '+label;
     catalogue();
    }
   }catch{
    message.textContent='Change unconfirmed. Reload to check the date and saved progress before retrying.';
    message.focus();
   }finally{
    controls.forEach(b=>b.disabled=false);busy=false;
   }
  }
  function offerGeneral(u,outcome){
   const old=state.progress.latest[u.id];
   if(old&&old.due>state.day){
    textBlock('Practice only. Your next review is due '+old.due+'.');
    return;
   }
   textBlock('Optional · Store the unit, outcome, date and review schedule in '+label+' on this device, unencrypted. Assisted and failed results appear in the General error book. Your answer is not stored.');
   const save=button('Save General result to '+label,()=>updateGeneral(u,outcome));
   save.id='save-general';
  }
  function catalogue(){
   screen('General practice');
   textBlock('Choose any level. Each check has a separate practice task. Suggested earlier steps are optional. Save individual results to record progress and schedule reviews. Mastery stays unchanged.');
   retentionList();
   overview();
   for(const strand of new Set(units.map(u=>u.strand))){
    textBlock(strand,'h2');
    const list=textBlock('','div');list.className='answers';
    for(const u of units.filter(x=>x.strand===strand).sort((a,b)=>a.level.localeCompare(b.level))){
     button(unitLabel(u),()=>diagnose(u),list);
    }
   }
   button('Back to foundations',redraw);
  }
  function earlier(u){
   const prev=u.before.map(k=>byId.get(k)).filter(Boolean);
   for(const step of prev)button('Earlier step · '+unitLabel(step),()=>diagnose(step));
   for(const tip of u.support)textBlock('Optional warm-up · '+tip);
  }
  function diagnose(u){
   screen(unitLabel(u));
   textBlock(u.strand+' · '+u.objective);
   textBlock(u.question,'h2');
   const hint=textBlock('');hint.setAttribute('role','status');
   const options=textBlock('','div');options.className='answers';
   let helped=false;
   u.choices.forEach((answer,index)=>button(answer,()=>feedback(u,index,helped),options));
   const controls=row();
   button('Show hint',()=>{helped=true;hint.textContent=u.hint},controls);
   button('Skip',()=>feedback(u,-1,false),controls);
   button('I can’t access this',()=>feedback(u,-2,false),controls);
   earlier(u);
   button('All General exercises',catalogue);
  }
  async function keep(u,attempt){
   if(busy)return;
   const previous=state.retention[u.id]?.at(-1)??null;
   if(!attempt&&!confirm('Delete all retention checks for '+u.title+' in '+label+'?'))return;
   busy=true;
   const controls=[...panel.querySelectorAll('button:not(:disabled)')];
   controls.forEach(b=>b.disabled=true);
   try{
    const extra=attempt?{variant:attempt.variant,outcome:attempt.result==='correct'?'independent':'failed'}:{};
    state.retention=await request(attempt?'retention-save':'retention-remove',{
     day:state.day,unit:u.id,consent:true,previous,...extra
    });
    catalogue();
    message.textContent=attempt?'Retention saved in '+label+' · Due '+state.retention[u.id].at(-1).due:
     'Retention removed from '+label;
   }catch{
    message.textContent='Change unconfirmed. Reload to check saved evidence and review dates.';
   }finally{
    controls.forEach(b=>b.disabled=false);
    busy=false;
    message.focus();
   }
  }
  function nextVariant(last){return last.variant==='A'?'B':'A'}
  function retentionList(){
   const entries=Object.entries(state.retention).sort((a,b)=>a[1].at(-1).due.localeCompare(b[1].at(-1).due));
   if(!entries.length)return;
   textBlock('Retention checks','h2');
   for(const [key,rows] of entries){
    const u=byId.get(key),last=rows.at(-1);
    textBlock(u.title+' · Due '+last.due,'h3');
    const details=textBlock('','details');
    textBlock(rows.length+' saved checks · '+u.title,'summary',details);
    for(const r of rows)textBlock(r.day+' · '+r.variant+' · '+r.outcome,'p',details);
    if(rows.length>=2&&rows.slice(-2).every(r=>r.outcome==='independent')){
     textBlock('Two independent answers on separate dates. Check transfer on an unfamiliar task before considering consolidation. Mastery is unchanged.');
    }
    if(last.due<=state.day){
     const variant=nextVariant(last);
     if(evidence.get(key)?.some(a=>a.variant===variant)){
      textBlock('Already opened on this page. Reload to retry this check.');
     }else button('Retention check · '+u.title,()=>openItem(u,variant));
    }
    button('Delete retention · '+u.title,()=>keep(u,null));
   }
  }
  const evidence=new Map();
  function alternatives(u,current=null){
   const attempts=evidence.get(u.id)||[];
   const saved=state.retention[u.id]||[];
   const last=saved.at(-1);
   const unused=['A','B'].filter(v=>![...attempts,...saved].some(a=>a.variant===v));
   textBlock('Reassessment','h2');
   textBlock('Unseen means absent from saved checks and this page. Reloading clears unsaved attempts. Mastery stays unchanged.');
   if(current?.result&&(!last||(last.due<=state.day&&last.variant!==current.variant))){
    textBlock('Optional · Save the unit, question ID, result, date and schedule in '+label+' on this device, unencrypted. No answer text is saved. The next check uses the other question.');
    button('Save retention to '+label,()=>keep(u,current));
   }
   const scored=attempts.filter(x=>x.result);
   const correct=scored.filter(x=>x.result==='correct').length;
   textBlock(correct+' independent answers from '+scored.length+' assessed alternatives. '+unused.length+' unseen.');
   if(correct===2){
    textBlock('Consider M3 · Proficient for review. First explain your method in your own words and solve a varied task independently. These choices alone cannot verify mastery.');
   }else if(scored.length){
    textBlock(correct===scored.length?'Collect M2 evidence by explaining your method in your own words.':'Practise with guidance, then try a different example independently.');
   }
   if(unused.length){
    button('Try an unseen question',()=>openItem(u,unused[0]));
   }else textBlock('No unseen questions left for this unit.');
  }
  function openItem(u,variant){
     const attempts=evidence.get(u.id)||[];
     const item=u.variants[variant==='A'?0:1];
     const attempt={result:null,variant};
     attempts.push(attempt);
     evidence.set(u.id,attempts);
     screen('Reassessment · '+u.title);
     textBlock(item.question,'h2');
     const answers=textBlock('','div');answers.className='answers';
     function finish(index){
      if(index<0){
       screen(index===-1?'Skipped':'Access barrier');
       textBlock('Unassessed. You can choose another exercise.');
      }else{
       attempt.result=index===item.answer?'correct':'incorrect';
       screen(index===item.answer?'Correct independently':'Needs practice');
       textBlock('Answer · '+item.choices[item.answer]);
       textBlock(item.why).className='note';
      }
      alternatives(u,attempt);
      button('Try the practice task',()=>practice(u));
      button('All General exercises',catalogue);
     }
     item.choices.forEach((choice,i)=>button(choice,()=>finish(i),answers));
     button('Skip',()=>finish(-1));
     button('I can’t access this',()=>finish(-2));

  }
  function feedback(u,index,helped){
   const correct=index===u.answer;
   const status=index===-1?'Skipped':index===-2?'Access barrier':
    !correct?'Needs practice':helped?'Correct with a hint':'Correct independently';
   screen(status);
   if(index<0){
    textBlock(index===-2?'Unassessed. Try larger text, ask someone to read aloud or choose another exercise.':'Unassessed. You can return at any time.');
   }else{
    textBlock('You chose · '+u.choices[index]);
    textBlock('Answer · '+u.choices[u.answer]);
    textBlock(u.why).className='note';
    if(!correct||helped)earlier(u);
    offerGeneral(u,!correct?'failed':helped?'assisted':'independent');
    alternatives(u);
   }
   button('Try the practice task',()=>practice(u),panel,true);
   button('All General exercises',catalogue);
  }
  function practice(u){
   screen('Practice · '+u.title);
   textBlock(u.task);
   textBlock('Answer aloud, on paper or with a tool of your choice. Compare your answer when ready.');
   const details=textBlock('','details');
   textBlock('Show criterion and example','summary',details);
   textBlock(u.criterion,'p',details);textBlock(u.model,'p',details);
   const next=units.find(x=>x.before.includes(u.id));
   if(next)button('Next · '+unitLabel(next),()=>diagnose(next),panel,true);
   button('All General exercises',catalogue);
  }
  function openRose(){rosePractice(state,redraw,textBlock,request);}
  function redraw(){
   integration.review=false;
   initialHome();
   button('General practice · L01–L06',catalogue);
   button('ROSE English · U1–U8',openRose);
   const description=document.createElement('p');
   description.textContent='Nothing saves automatically. Save a review to keep only the skill, interval stage and due date in '+label+' on this device, unencrypted. The error book is temporary.';
   panel.append(description);
   const heading=document.createElement('h2');
   heading.textContent='Saved reviews · '+label;panel.append(heading);
   const cards=Object.values(state.cards).sort((a,b)=>a.due.localeCompare(b.due));
   if(!cards.length)panel.append('No saved reviews.');
   for(const card of cards){
    const index=items.findIndex(t=>t[2]===card.skill);
    const name=items[index][1];
    const title=document.createElement('p');
    title.textContent=name+' · Due '+card.due;panel.append(title);
    const controls=row();
    if(card.due<=state.day)button('Review '+name,()=>{
     integration.review=true;i=index;log=[];ask((card.stage+1)%2)
    },controls,true);
    button('Remove '+name,()=>mutate('foundation-remove',card.skill),controls);
   }
  }
  let busy=false;
  async function mutate(op,skill,status){
   if(busy)return;
   busy=true;
   const controls=[...panel.querySelectorAll('button:not(:disabled)')];
   controls.forEach(b=>b.disabled=true);
   try{
    state.cards=await request(op,{skill,status,consent:true,day:state.day,previous:state.cards[skill]?.due??null});
    if(op==='foundation-remove'){
     message.textContent='Review removed from '+label;redraw();
    }else{
     message.textContent='Saved in '+label+' · Due '+state.cards[skill].due;
     by('save-review').remove();
     message.focus();
    }
   }catch{
    message.textContent='Could not confirm the change. Reload to check your profile and review dates.';
    message.focus();
   }finally{
    controls.forEach(b=>b.disabled=false);busy=false;
   }
  }
  integration={advice:state.advice,review:false,back:redraw,offer(skill,status){
   if(!state.advice[skill][status])return;
   if(status==='Needs practice'||status==='Correct with a hint'){
    button('Explore General suggestions',catalogue);
   }
   const card=state.cards[skill];
   if(card&&card.due>state.day)return;
   const control=button('Save review to '+label,()=>mutate('foundation-save',skill,status));
   control.id='save-review';
  }};
  home=redraw;
  function scheduledReview(){
   const match=/^#review\/(General|Retention)\/([a-z]+-\d+)\/(\d{4}-\d{2}-\d{2})$/.exec(location.hash);
   if(match){
    const [,source,key,due]=match;
    const unit=byId.get(key);
    const last=source==='General'?state.progress.latest[key]:state.retention[key]?.at(-1);
    if(unit&&last?.due===due&&due<=state.day){
     if(source==='General')diagnose(unit);
     else openItem(unit,nextVariant(last));
     return;
    }
   }
   catalogue();
   message.textContent='Local profile · '+label+' · This review is no longer available or not yet due. Check Today for current reviews.';
   message.focus();
  }
  // A reused tab or history restoration needs a fresh profile snapshot.
  window.addEventListener('hashchange',()=>location.reload());
  window.addEventListener('pageshow',event=>{if(event.persisted)location.reload()});
  if(location.hash.startsWith('#review'))scheduledReview();
  else if(location.hash==='#rose')openRose();else if(location.hash==='#general')catalogue();else redraw();
 }catch{
  show('FOUNDATIONS','Profile unavailable','<p>Open study with your private session link and try again.</p>');
 }
})();
