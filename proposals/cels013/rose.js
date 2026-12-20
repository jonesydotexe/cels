'use strict';
// Temporary by default. Only explicit actions change the active local profile.
function rosePractice(state, back, textBlock, request){
 const lesson=state.rose, profile=state.profile;
 const byKey=new Map(lesson.map(x=>[x.root.canonical_id,x]));
 const statuses={'Correct independently':'independent','Correct with a hint':'assisted','Needs practice':'failed'};
 let pending=false;
 async function update(key,notice,mode,outcome){
  if(pending)return;
  pending=true;
  const controls=[...panel.querySelectorAll('button:not(:disabled)')];
  controls.forEach(b=>b.disabled=true);
  try{
   state.rose_progress=await request(outcome?'rose-save':'rose-remove',{
    day:state.day,canonical_id:key,consent:true,mode,outcome,
    previous:state.rose_progress.latest[key]??null
   });
   if(outcome){
    notice.textContent='Saved in '+profile+' · Due '+state.rose_progress.latest[key].due;
    by('save-rose').remove();
   }else{
    menu();
    notice=by('rose-status');
    notice.textContent='Removed '+key+' history from '+profile;
   }
  }catch{
   notice.textContent='Change unconfirmed. Reload to check saved results and dates before retrying.';
  }finally{
   controls.forEach(b=>b.disabled=false);
   pending=false;
   notice.focus();
  }
 }
 function statusBox(){
  const notice=textBlock('');
  notice.setAttribute('role','status');notice.tabIndex=-1;notice.id='rose-status';
  return notice;
 }
 function offer(key,mode,status){
  const previous=state.rose_progress.latest[key];
  if(previous&&previous.due>state.day){
   textBlock('Practice only. Your next review is due '+previous.due+'.');
   return;
  }
  textBlock('Optional · Save the root ID, mode, outcome and review dates in '+profile+' on this device, unencrypted. Assisted and failed results enter the ROSE error book. Your typed answer is never saved.');
  const notice=statusBox();
  button('Save ROSE result to '+profile,()=>update(key,notice,mode,statuses[status])).id='save-rose';
 }
 function records(){
  const {latest,errors}=state.rose_progress;
  const cards=Object.values(latest).sort((a,b)=>a.due.localeCompare(b.due));
  textBlock('Progress and reviews','h2');
  textBlock(cards.length+' of '+lesson.length+' roots recorded · '+cards.filter(c=>c.due<=state.day).length+' due');
  const notice=statusBox();
  for(const card of cards){
   const key=card.canonical_id;
   const item=byKey.get(key);
   const box=textBlock('','details');
   textBlock(key+' · '+card.outcome+' · Due '+card.due,'summary',box);
   textBlock(item.root.word+' · '+card.mode+' · '+card.day+' · Interval stage '+(card.stage+1)+' of 7','p',box);
   button('Practise '+key,()=>round([item],'Retrieval','Practice'),box);
   button('Remove history for '+key,()=>{
    if(confirm('Remove all reviews and error entries for '+key+' in '+profile+'?'))update(key,notice);
   },box);
  }
  if(errors.length)textBlock('ROSE error book','h2');
  for(const entry of errors){
   const item=byKey.get(entry.canonical_id);
   const box=textBlock('','details');
   textBlock(entry.canonical_id+' · '+entry.day+' · '+entry.mode+' · '+entry.outcome,'summary',box);
   textBlock('Correction · '+item.root.word+' — '+item.role+'.','p',box);
   textBlock(item.example,'p',box);
   button('Try again · '+entry.canonical_id,()=>round([item],entry.mode,'Practice'),box);
  }
 }
 const stages=[1,2,4,8];
 function page(title,caption){
  panel.replaceChildren();
  textBlock(caption,'small');
  const h=textBlock(title,'h1');h.tabIndex=-1;h.focus();
 }
 function menu(){
  page('English roots','GENERAL · ROSE · PROPOSED PRACTICE');
  textBlock('Choose a cumulative stage. Recognition asks what a word does in a sentence. Retrieval asks you to supply the word from memory.');
  textBlock('Only the target words follow the U limit. Examples use everyday English. Save individual results to schedule reviews. Recognition and retrieval share one date per root. Mastery stays unchanged.');
  for(const stage of stages){
   const deck=lesson.filter(x=>x.root.stage<=stage);
   const heading='U'+stage;
   textBlock(heading+' · '+deck.length+(stage===1?' root':' roots'),'h2');
   const suggestion=state.rose_progress.suggestions[stage];
   if(suggestion){
    const item=byKey.get(suggestion.canonical_id);
    button(heading+' · '+suggestion.reason+' · '+suggestion.mode,
     ()=>round([item],suggestion.mode,heading+' · Suggested'),panel,true);
   }else{
    textBlock('No reviews due at this stage. You can still practise.');
   }
   const controls=row();
   for(const mode of ['Recognition','Retrieval']){
    button(heading+' '+mode,()=>round(deck,mode,heading),controls);
   }
  }
  records();
  button('Back to foundations',back);
 }
 function round(deck,mode,heading){
  const recall=mode==='Retrieval';
  const results=[];
  function ask(){
   const item=deck[results.length];
   if(!item){
    page('Practice complete',heading+' · '+mode);
    const count=status=>results.filter(x=>x===status).length;
    textBlock('Correct independently · '+count('Correct independently')+' of '+deck.length);
    const list=textBlock('','ol');
    deck.forEach(({root},i)=>textBlock(root.canonical_id+' · '+root.word+' · '+results[i],'li',list));
    button('Try again',()=>round(deck,mode,heading));
    button('Choose a stage',menu);
    return;
   }
   const {root,role,distractor,example,cue}=item;
   const caption=heading+' · '+mode+' · '+(results.length+1)+' of '+deck.length;
   let helped=false;
   function finish(status){
    results.push(status);
    page(status,caption);
    if(status==='Skipped'||status==='Access barrier'){
     textBlock('Unassessed. Try another mode or return later.');
    }else{
     textBlock(root.canonical_id+' · '+root.word,'h2');
     textBlock(example);
     textBlock(role+'.').className='note';
     offer(root.canonical_id,mode,status);
     if(root.word==='i')textBlock('The canonical spelling is lowercase i. English sentences use capital I.');
    }
    button(results.length===deck.length?'See results':'Next root',ask,panel,true);
    button('Choose a stage',menu);
   }
   function check(correct){
    finish(correct?(helped?'Correct with a hint':'Correct independently'):'Needs practice');
   }
   page(recall?'Recall the word':'What does “'+root.word+'” do here?',caption);
   const prompt=textBlock(recall?cue:example);
   prompt.id='rose-prompt';
   if(recall){
    const form=textBlock('','form');
    form.autocomplete='off';
    const label=textBlock('Missing word','label',form);
    label.htmlFor='rose-word';
    const input=document.createElement('input');
    input.id='rose-word';input.required=true;input.maxLength=40;
    input.autocapitalize='none';input.spellcheck=false;
    input.setAttribute('aria-describedby','rose-prompt rose-hint');
    form.append(input);
    const submit=textBlock('Check word','button',form);
    submit.type='submit';submit.className='primary';
    form.onsubmit=e=>{
     e.preventDefault();
     const answer=input.value.trim().toLowerCase();
     if(!answer){input.setCustomValidity('Enter a word or choose Skip.');input.reportValidity();return;}
     check(answer===root.word);
    };
    input.oninput=()=>input.setCustomValidity('');
   }else{
    const choices=[role,distractor];
    if(Math.random()<0.5)choices.reverse();
    const list=textBlock('','div');list.className='answers';
    for(const choice of choices)button(choice,()=>check(choice===role),list);
   }
   const hint=textBlock('');hint.id='rose-hint';hint.setAttribute('role','status');
   const controls=row();
   button('Show hint',()=>{helped=true;hint.textContent=recall?role+'.':'Read the sentence aloud. '+cue},controls);
   button('Skip',()=>finish('Skipped'),controls);
   button('I can’t access this',()=>finish('Access barrier'),controls);
   button('Choose a stage',menu);
  }
  ask();
 }
 menu();
}
