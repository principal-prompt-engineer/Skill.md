#!/usr/bin/env node
// Load a built page in jsdom, press the keys each card's rule names and check the card lights up.
//   npm i jsdom   (once)      node verify_page.js page.html
const {JSDOM}=require('jsdom');const fs=require('fs');
let html=fs.readFileSync(process.argv[2],'utf8').replace(/data:image\/png;base64,[A-Za-z0-9+\/=]+/g,'data:image/png;base64,AAAA');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){
 w.HTMLCanvasElement.prototype.getContext=()=>new Proxy({},{get:(t,k)=>typeof t[k]=='undefined'?()=>{}:t[k],set:(t,k,v)=>{t[k]=v;return true}});
 w.matchMedia=w.matchMedia||(()=>({matches:false}));w.requestAnimationFrame=()=>0;
 w.Image=class{constructor(){setTimeout(()=>this.onload&&this.onload(),0)}set src(v){}};
 w.addEventListener('error',e=>errs.push(e.message))}});
const w=dom.window,d=w.document,cards=[...d.querySelectorAll('.card')];
const key=c=>new w.KeyboardEvent('keydown',{code:c,bubbles:true});const up=c=>new w.KeyboardEvent('keyup',{code:c,bubbles:true});
let ok=0,bad=0,skipped=0;
function press(codes){codes.forEach(c=>w.dispatchEvent(key(c)))}function release(codes){codes.forEach(c=>w.dispatchEvent(up(c)))}
setTimeout(()=>{
 const CFGt=JSON.parse(html.match(/const CFG=(\{.*?\});const SH/s)[1].replace(/<\\\//g,'</'));
 let i=0;for(const g of CFGt.groups)for(const c of g.cards){const el=cards[i++],r=c.rule;
  if(!r){skipped++;continue}
  let codes=[];
  if(r.none){w.dispatchEvent(new w.Event('blur'));}
  else if(r.double){codes=[r.double[0]];press(codes);release(codes);press(codes)}
  else{codes=(r.all||[]).map(gp=>gp[0]);press(codes)}
  const lit=el.classList.contains('on');(lit?ok++:bad++);if(!lit)console.log('NOT lit:',c.title,JSON.stringify(r));
  release(codes);w.dispatchEvent(new w.Event('blur'))}
 console.log(`cards ${cards.length}, rule checks passed ${ok}, failed ${bad}, no rule ${skipped}, script errors ${errs.length}`);
 if(errs.length)console.log(errs.join('\n'));process.exit(bad||errs.length?1:0)},50);
