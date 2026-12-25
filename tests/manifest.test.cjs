const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const scripts=Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g),m=>m[1]);
const main=scripts[0];
const exportFn=main.slice(main.indexOf('    function getEntry()'),main.indexOf('    function validateEntry()'));
function entry(fields,registry,painted=true){
  const fieldValues={outfitId:'outfit-sample',outfitName:'Sample',outfitDescription:'Description',outfitTint:'#ffffff',outfitUnlock:'',...fields};
  const names=['front','right','back','left'];
  const result=vm.runInNewContext(exportFn+'\ngetEntry()',{
    document:{getElementById:(id)=>({value:fieldValues[id]})},registry,names,state:{sides:Object.fromEntries(names.map(n=>[n,{img:painted&&n==='front'?{}:null}]))}
  });
  return JSON.parse(JSON.stringify(result));
}
test('free manifest entry contains no unlock and exact texture path',()=>{
  const result=entry({},[]);
  assert.deepEqual(result.issues,[]);
  assert.deepEqual(result.entry,{id:'outfit-sample',name:'Sample',path:'assets/outfit-textures/outfit-sample-v2.png',tint:'#ffffff',description:'Description'});
});
test('all game festival seasons map to the existing unlock schema',()=>{
  for(const season of ['spring','summer','fall','winter']){
    const result=entry({outfitUnlock:season},[]);
    assert.deepEqual(result.issues,[]);
    assert.deepEqual(result.entry.unlock,{type:'festival',season});
  }
});
test('duplicate IDs and duplicate paths are independently rejected',()=>{
  assert.match(entry({},[{id:'outfit-sample',path:'other'}]).issues.join(),/already exists/);
  assert.match(entry({},[{id:'other',path:'assets/outfit-textures/outfit-sample-v2.png'}]).issues.join(),/already exists/);
});
test('invalid id, name, tint, season, offline registry and empty canvas are blocked',()=>{
  assert.equal(entry({outfitId:'../bad',outfitName:'',outfitTint:'no',outfitUnlock:'autumn'},null,false).issues.length,6);
});
test('embedded viewer and editor syntax is valid and comparison renders same model without duplicate WebGL context',()=>{
  for(const s of scripts) new vm.Script(s);
  const embedded=Array.from(html.matchAll(/data:application\/javascript;base64,([^"]+)"/g),m=>Buffer.from(m[1],'base64').toString());
  for(const s of embedded)new vm.Script(s);
  const viewer=embedded.at(-1);
  assert.match(viewer,/c\.drawImage\(self\.canvas/);
  assert.match(viewer,/self\.setLighting\(true\);self\.renderer\.render/);
  assert.match(viewer,/self\.setLighting\(false\)/);
  assert.equal((viewer.match(/new THREE\.WebGLRenderer/g)||[]).length,1);
});
