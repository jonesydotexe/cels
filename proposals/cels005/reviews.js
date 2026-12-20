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
  function redraw(){
   integration.review=false;
   initialHome();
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
