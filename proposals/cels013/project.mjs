// Run with a trusted Phase 4 core/lexical directory. Output goes to stdout.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const dir = process.argv[2];
const pins = {
  canonical:'6227d6b5fba2686bcf5ffbff0bab8ba40d86f7bd6da7da01f3f144d43910ed97',
  index:'37a2f715b44807f4f2fbde15b3dfc375f22dd2d30d4516174679118330873851',
  service:'785356014de3c4015d6c601b5126213cac215106bf87b4e67e1ead93f693b10a',
  u512:'1454c4787a758fba914ab4e50edd7b678a68f199ca3f8ac65466f6fe1f634d7f'
};
for (const [file,digest] of Object.entries(pins)) {
  assert.equal(createHash('sha256').update(readFileSync(join(dir,file+'.mjs'))).digest('hex'),digest,file);
}
const {forCELS}=await import(pathToFileURL(join(dir,'service.mjs')));
const service=forCELS();
const probe=forCELS([{id:'probe',word:'be'}]);
assert.equal(service.canonical.size,512);
for (const stage of [1,2,4,8,16,32,64,128,256,512]) {
  const rows=service.search('',{stage});
  assert.equal(rows.length,stage);
  assert.deepEqual(rows,probe.search('',{stage}));
  assert.equal(probe.search('',{stage,includeExtensions:true}).length,stage+1);
  rows.forEach((row,i)=>assert.equal(row,service.canonical.byId('RV-'+String(i+1).padStart(3,'0'))));
}
const roots=service.search('',{stage:8}).map(({canonical_id,word,rank,stage})=>({canonical_id,word,rank,stage}));
console.log(JSON.stringify(roots,null,2));
