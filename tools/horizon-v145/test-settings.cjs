const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2],'utf8'),i=s.indexOf('const RallyVisualV124=(()=>{'),j=s.indexOf(' function cloudShade(',i);
const code=s.slice(i,j)+';return {opts,install};})();globalThis.visual=RallyVisualV124;';
function open(storage={},url=''){
 let events={};const ui={checked:false,addEventListener:(k,f)=>events[k]=f};
 const box={URLSearchParams,location:{search:url},localStorage:{getItem:k=>storage[k]??null,setItem:(k,v)=>storage[k]=v},document:{getElementById:id=>id==='visual124-horizon'?ui:null}};
 vm.createContext(box);vm.runInContext(code,box);box.visual.install();
 return {o:box.visual.opts,ui,change(v){ui.checked=v;events.change();}};
}
const st={};let v=open(st);assert.equal(v.ui.checked,false);assert.equal(v.o.horizon,false);v.change(true);assert.equal(JSON.parse(st['rally.visual124']).horizon,true);
v=open(st);assert.equal(v.ui.checked,true);assert.equal(v.o.horizon,true);assert.equal(open(st,'?horizon144=0').o.horizon,false);assert.equal(open({},'?horizon144=1').o.horizon,true);assert.equal(open({},'?visual124=1').o.horizon,false);
v.change(false);assert.equal(open(st).o.horizon,false);
const html=fs.readFileSync(process.argv[3],'utf8');assert(html.includes('id="visual124-horizon"')&&html.includes('Monte Carlo SS09 only · restart stage'));
assert(s.includes('"weatherGrade","horizon"')||s.includes('"atmosphere","horizon"'));
console.log(JSON.stringify({defaultOff:true,checkedPersistence:true,reloadPreference:true,explicitUrlOn:true,explicitUrlOff:true,generalVisualPresetLeavesOff:true,checkboxLabel:true,controllerFocusList:true}));
