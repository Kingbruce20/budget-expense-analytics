// Node-based smoke test using a lightweight DOM and canvas mock.
// This checks application behavior, not real-browser rendering.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname,'../output/index.html'),'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
class Element {
  constructor(tag='div',text=''){this.tagName=tag;this.textContent=text;this.children=[];this.style={setProperty(){}};this.attrs={};this.classList={toggle(){}};this.value='';this.disabled=false;this.events={};}
  append(...els){this.children.push(...els);if(this.tagName==='select'&&!this.value&&els[0])this.value=els[0].value}
  replaceChildren(...els){this.children=[];if(this.tagName==='select')this.value='';this.append(...els)}
  add(el){this.append(el)}
  setAttribute(k,v){this.attrs[k]=v}
  addEventListener(k,v){this.events[k]=v}
  getBoundingClientRect(){return {width:600,height:250,left:0,top:0}}
  getContext(){return new Proxy({createLinearGradient(){return {addColorStop(){}}}},{get:(o,k)=>o[k]??(()=>{}),set:(o,k,v)=>(o[k]=v,true)})}
  get valueAsNumber(){return this.value===''?NaN:Number(this.value)}
}
const nodes=new Map();
const document={documentElement:{dataset:{theme:'dark'}},createElement:tag=>new Element(tag),getElementById:id=>{if(!nodes.has(id))nodes.set(id,new Element(['period','category','type','sort'].includes(id)?'select':'div'));return nodes.get(id)}};
for(const [id,v] of Object.entries({budget:'2600',type:'all',sort:'dateDesc',search:''}))document.getElementById(id).value=v;
const context=vm.createContext({document,Option:class extends Element {constructor(text,value){super('option',text);this.value=value}},window:{devicePixelRatio:1,addEventListener(){}},getComputedStyle:()=>({getPropertyValue:()=>'#9ca3af'}),console,Intl,Date,Map,Set,Math,Number});
vm.runInContext(js,context);
const run=(s)=>vm.runInContext(s,context);
assert.equal(run("sum(data,'income')"),27600);
assert.equal(run("sum(data,'expense')"),14983);
assert.equal(run('chartData.at(-1).net'),12617);
assert.equal(run("lastRows.length"),114);
assert.equal(nodes.get('transactions').children.length,10);
assert.equal(nodes.get('pageLabel').textContent,'1–10 of 114 records');
nodes.get('next').onclick();
assert.equal(nodes.get('pageLabel').textContent,'11–20 of 114 records');
nodes.get('period').value='2026-01';nodes.get('period').events.change();
assert.equal(run("sum(selectedPeriod(),'expense')"),2493);
nodes.get('category').value='cat:Housing';nodes.get('category').events.change();
assert.equal(run("sum(selectedRows(),'expense')"),1520);
assert.equal(run('chartData[0].e'),2493);
assert.equal(nodes.get('budgetActual').textContent,'$2,493.00');
nodes.get('theme').onclick();assert.equal(document.documentElement.dataset.theme,'light');
assert.equal(run(`parseCSV('date,type,category,amount\\n2026-01-01,expense,"Food, groceries",12.50')[0].category`),'Food, groceries');
assert.throws(()=>run(`parseCSV('date,type,category,amount\\n2026-02-30,income,Test,1')`),/Row 2/);
assert.throws(()=>run(`parseCSV('date,type,category,amount\\n2026-01-01,expense,A,-3')`),/Row 2/);
assert.throws(()=>run(`parseCSV('date,type,category,amount\\n2026-01-01,expense,A,3.123')`),/Row 2/);
assert.equal(run(`csvCell('=1+1')`),'"\'=1+1"');
nodes.get('reset').onclick();assert.equal(nodes.get('period').value,'all');assert.equal(run("lastRows.length"),114);
console.log('Dashboard JavaScript logic smoke tests passed.');
