'use strict';
const el=id=>document.getElementById(id);
const token=sessionStorage.getItem('session');
let ticket=null, active='', busy=false;
function controls(){
 for(const id of ['alias','archive','allowExport','preview','allowRestore','cancel'])
  el(id).disabled=busy||!active;
 el('download').disabled=busy||!active||!el('allowExport').checked;
 el('restore').disabled=busy||!ticket||!el('allowRestore').checked;
}
function reset(){
 ticket=null;
 el('confirm').hidden=true;
 el('allowRestore').checked=false;
 el('summary').textContent='';
 el('error').textContent='';
 controls();
}
async function request(route,headers={},body=null){
 const res=await fetch('/backup/'+route,{method:'POST',headers:{'X-Session':token,...headers},body});
 if(res.status===403)throw Error('Check your consent and reopen the private study link if needed.');
 if(!res.ok)throw Error((await res.json()).error);
 return route==='export'?res.blob():res.json();
}
async function run(task){
 if(busy)return;
 busy=true;controls();el('error').textContent='';
 try{await task();}
 catch(e){
  el('error').textContent=e instanceof TypeError?'Connection interrupted. Check the profile before retrying.':e.message;
  el('error').focus();
 }finally{busy=false;controls();}
}
function announce(text){
 el('summary').textContent=text;
 el('summary').focus();
}
el('allowExport').onchange=el('allowRestore').onchange=controls;
el('alias').oninput=el('archive').onchange=reset;
el('cancel').onclick=()=>{reset();el('archive').value='';el('alias').value='';el('archive').focus();};
el('download').onclick=()=>run(async()=>{
 if(!el('allowExport').checked)return;
 el('allowExport').checked=false;
 el('downloadStatus').textContent='';
 const blob=await request('export',{'X-Consent':'export'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);a.download='cels-backup.json';
 document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),30000);
 el('downloadStatus').textContent='Download requested. Check your downloads before closing.';
 el('downloadStatus').focus();
});
el('preview').onclick=()=>run(async()=>{
 reset();
 const file=el('archive').files[0], alias=el('alias').value;
 if(!file||!file.size||file.size>32*1024*1024)throw Error('Choose a non-empty backup up to 32 MiB.');
 if(!/^[a-z][a-z0-9_-]{0,31}$/.test(alias))throw Error('Check the new profile alias against the naming rules.');
 const result=await request('preview',{'X-New-Profile':alias},file);
 const c=result.counts;
 ticket=result.ticket;
 el('consentText').textContent='I agree to create '+alias+' with this data in unencrypted local storage.';
 el('confirm').hidden=false;
 announce('Valid v'+result.version+' backup for '+alias+'\nAttempts: '+c.attempts+'\nJudgements: '+c.judgements+'\nSaved reviews: '+c.foundation_cards+'\nGeneral results: '+(c.general_history||0)+'\nROSE results: '+(c.rose_history||0)+'\nRetention checks: '+(c.retention_history||0));
});
el('restore').onclick=()=>run(async()=>{
 if(!ticket||!el('allowRestore').checked)return;
 const headers={'X-New-Profile':el('alias').value,'X-Preview':ticket,'X-Consent':'restore'};
 const file=el('archive').files[0];
 reset();
 const result=await request('restore',headers,file);
 el('archive').value='';el('alias').value='';
 announce('Created '+result.created+'. '+active+' remains active. To open the restored profile, run python3 study.py --profile '+result.created);
});
reset();
el('allowExport').checked=false;
run(async()=>{
 active=(await request('info')).profile;
 el('profile').textContent='Active profile · '+active;
});
