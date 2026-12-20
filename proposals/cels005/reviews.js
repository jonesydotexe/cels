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
// Responses stay in this view and never enter the profile save flow.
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
  function catalogue(){
   screen('General practice');
   textBlock('Choose any level. Each check has a separate practice task. Suggested earlier steps are optional. Nothing here changes your profile, mastery or review dates.');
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
  function redraw(){
   integration.review=false;
   initialHome();
   button('General practice · L01–L03',catalogue);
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
   const card=state.cards[skill];
   if(card&&card.due>state.day)return;
   const control=button('Save review to '+label,()=>mutate('foundation-save',skill,status));
   control.id='save-review';
  }};
  home=redraw;
  redraw();
 }catch{
  show('FOUNDATIONS','Profile unavailable','<p>Open study with your private session link and try again.</p>');
 }
})();
