const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const script=fs.readFileSync(__dirname+'/CELS-003.html','utf8').split('<script>')[1].split('</script>')[0]
const els={}
class Element{
 constructor(){this.children=[];this.style={};this.classList={toggle:()=>true}}
 set innerHTML(x){this.html=x;this.children=[];this.parts={};els.hint=new Element()}
 querySelector(x){return this.parts[x]??=new Element()}
 append(x){this.children.push(x)}
 focus(){}
 setAttribute(){}
 click(){this.onclick?.({target:this})}
}
let blob
const ctx=vm.createContext({document:{body:new Element(),createElement:()=>new Element(),getElementById:x=>els[x]??=new Element()},Blob,URL:{createObjectURL:b=>{blob=b}},setTimeout:()=>{},Date:class extends Date{constructor(){super(2027,11,31,16)}}})
const run=s=>vm.runInContext(s,ctx)
run(script)
const check=(expr,want)=>assert.equal(run(expr),want,expr)
for(let i=0;i<4;i++)for(let v=0;v<2;v++)for(let hint of [false,true])for(let j=-2;j<3;j++){
 run('i='+i+';notes=[];ask('+v+')')
 const p=els.panel, row=p.children[0]
 if(hint)row.children[0].click()
 if(j<0)row.children[-j].click()
 else p.querySelector('.answers').children[j].click()
 const correct=[[1,0],[2,0],[0,2],[1,2]][i][v]===j
 check('log.at(-1).status',j===-2?'Access barrier':j===-1?'Skipped':correct?(hint?'Correct with a hint':'Correct independently'):'Needs practice')
 check('notes.length',0)
 const add=p.children.find(x=>x.textContent?.startsWith('Add to'))
 assert.equal(!!add,j>=0&&(!correct||hint))
 if(add){add.click();check('notes[0].due','2028-01-01');check('notes.length',1)}
}
run('home()');els.panel.children[0].click()
for(let j of [1,2,0,1]){
 els.panel.querySelector('.answers').children[j].click()
 els.panel.children.at(-1).children[0].click()
}
assert.match(els.panel.html,/Your next steps/)
check('log.length',4)
els.entries.children.at(-1).click()
blob.text().then(x=>{const n=JSON.parse(x).notes;assert.equal(n.length,1);assert.equal(n[0].choice,'4');els.entries.children[1].click();check('notes.length',0);console.log('PASS 80 paths, completion, opt-in export, year rollover and removal')})
