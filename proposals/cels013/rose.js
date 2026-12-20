'use strict';
// Called from the integrated study client. Nothing is persisted or submitted.
function rosePractice(lesson, back, textBlock){
 const stages=[1,2,4,8];
 function page(title,caption){
  panel.replaceChildren();
  textBlock(caption,'small');
  const h=textBlock(title,'h1');h.tabIndex=-1;h.focus();
 }
 function menu(){
  page('English roots','GENERAL · ROSE · PROPOSED PRACTICE');
  textBlock('Choose a cumulative stage. Recognition asks what a word does in a sentence. Retrieval asks you to supply the word from memory.');
  textBlock('Only the target words follow the U limit. Examples use everyday English. Answers stay on this screen and never affect mastery or reviews.');
  for(const stage of stages){
   const deck=lesson.filter(x=>x.root.stage<=stage);
   const heading='U'+stage;
   textBlock(heading+' · '+deck.length+(stage===1?' root':' roots'),'h2');
   const controls=row();
   for(const mode of ['Recognition','Retrieval']){
    button(heading+' '+mode,()=>round(deck,mode,heading),controls);
   }
  }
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
