(()=>{
const D=JSON.parse(document.getElementById('data').textContent);
const esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const $=(q,r=document)=>r.querySelector(q),$$=(q,r=document)=>[...r.querySelectorAll(q)];
const el=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
let M=D.slides,i=0,mode='normal',zoom=1,notesOn=true,isDirty=false,handle=null;
const I={
 save:'<path d="M5 3h11l5 5v13H3V3z M7 3v6h9V3 M7 21v-7h10v7"/>',
 undo:'<path d="M9 7 4 12l5 5 M4 12h10a6 6 0 0 1 0 12" transform="translate(0 -3)"/>',
 redo:'<path d="M15 7l5 5-5 5 M20 12H10a6 6 0 0 0 0 12" transform="translate(0 -3)"/>',
 dup:'<path d="M8 8h13v13H8z M16 8V3H3v13h5"/>',
 del:'<path d="M4 7h16 M9 7V4h6v3 M6 7l1 14h10l1-14"/>',
 show:'<path d="M2 4h20 M4 4v11h16V4 M12 15v5 M8 21h8 M10 7l5 3-5 3z"/>',
 pres:'<path d="M2 4h13v10H2z M18 4h4v10h-4 M6 20h12"/>',
 normal:'<path d="M3 4h18v16H3z M9 4v16"/>',
 grid:'<path d="M3 4h7v6H3z M14 4h7v6h-7z M3 14h7v6H3z M14 14h7v6h-7z"/>',
 notes:'<path d="M4 4h16v12H9l-5 5z"/>',
 fit:'<path d="M8 3H3v5 M16 3h5v5 M8 21H3v-5 M16 21h5v-5"/>',
 side:'<path d="M3 4h18v16H3z M9 4v16 M17 9l-3 3 3 3"/>',
 prev:'<path d="M15 5l-7 7 7 7"/>',next:'<path d="M9 5l7 7-7 7"/>',
 pen:'<path d="M4 20l1-5L16 4l4 4L9 19z"/>',
 laser:'<circle cx="12" cy="12" r="4"/><path d="M12 2v3 M12 19v3 M2 12h3 M19 12h3"/>',
 black:'<path d="M3 4h18v13H3z M9 8l6 5 M15 8l-6 5 M12 17v4 M8 21h8"/>',
 add:'<path d="M12 5v14 M5 12h14"/>',
 cam:'<rect x="2" y="6" width="14" height="12" rx="2"/><path d="M16 10l6-3v10l-6-3z"/>',
 x:'<path d="M5 5l14 14 M19 5 5 19"/>'};
const ic=n=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${I[n]}</svg>`;
const b=(a,n,t,l='')=>`<button data-a="${a}" title="${t}" aria-label="${t}">${ic(n)}${l?`<span>${l}</span>`:''}</button>`;
const app=el('div');app.id='app';app.innerHTML=`
<header id="top"><b>${esc(D.title)}</b><em id="msg"></em>
 ${b('save','save','Save (Ctrl+S)','Save')}${b('undo','undo','Undo (Ctrl+Z)')}${b('redo','redo','Redo (Ctrl+Y)')}<i></i>
 ${b('add','add','New slide','New slide')}${b('dup','dup','Duplicate slide','Duplicate slide')}${b('del','del','Delete slide','Delete slide')}<i></i>
 ${b('start','show','Slide show from beginning (F5)','From beginning')}${b('current','show','Slide show from current slide (Shift+F5)','From current slide')}${b('presenter','pres','Presenter view (Alt+F5)','Presenter view')}
</header>
<div id="body"><aside id="rail"><button data-a="rail" id="collapse" title="Show or hide slides">${ic('side')}</button><div id="thumbs"></div></aside>
 <main id="main"><div id="canvas"><div id="frame"></div></div><textarea id="notes" placeholder="Click to add notes"></textarea></main>
 <div id="sorter"></div></div>
<footer id="status"><span id="count"></span><span>${esc(D.language||'')}</span><u></u>
 ${b('notes','notes','Notes','Notes')}${b('normal','normal','Normal')}${b('sorter','grid','Slide sorter')}${b('current','show','Slide show')}
 <button data-a="zout" title="Zoom out">−</button><input id="zoom" type="range" min="50" max="200" value="100"><button data-a="zin" title="Zoom in">+</button><span id="zl">100%</span>${b('fit','fit','Fit slide to window')}
</footer>
<div id="show"><div id="pnext"><label>Next slide</label><div id="nextframe"></div><label>Notes</label><div id="pnotes"></div><div class="fs"><button data-a="bigger">A+</button><button data-a="smaller">A−</button></div></div>
 <div id="live"><div id="stagebox"><div id="stage"></div><canvas id="ink" width="1920" height="1080"></canvas><div id="dot"></div><video id="cam" autoplay muted playsinline></video><div id="blk"></div></div></div>
 <div id="pbar">${b('pv','prev','Previous')}<span id="pcount"></span>${b('nx','next','Next')}${b('pgrid','grid','See all slides')}${b('pen','pen','Pen')}${b('laser','laser','Laser pointer')}${b('cam','cam','Speaker camera')}${b('black','black','Black screen (B)')}${b('end','x','End show (Esc)','End show')}
  <span id="clock" title="Click to restart">00:00</span></div>
 <div id="strip"></div><div id="hint"></div></div>
<div id="menu"><button data-m="dup">Duplicate slide</button><button data-m="up">Move up</button><button data-m="down">Move down</button><button data-m="del">Delete slide</button></div>
<div id="newmenu"><button data-t="title">Title &amp; subtitle</button><button data-t="bullets">Key points</button><button data-t="code">Code block</button><button data-t="cards">Flashcards</button></div>`;
document.body.append(app);
const G=id=>document.getElementById(id);

function build(m,n){const t=document.createElement('template');t.innerHTML=m.html;const s=t.content.firstElementChild;
 $$('img[data-photo]',s).forEach(x=>x.src=D.photo);
 if(n>0&&D.header){const h=el('div','hd2');h.textContent=D.header;s.append(h)}
 return s}
function still(m,n){const s=build(m,n);s.classList.add('on');$$('[id]',s).forEach(x=>{if(x.id!='photo')x.removeAttribute('id')});s.removeAttribute('id');
 const f=el('div','mini');f.append(s);return f}
function fitMini(root){$$('.mini',root).forEach(f=>{const w=f.clientWidth;if(w)f.firstElementChild.style.transform=`scale(${w/1920})`})}

/* ---------- normal view: text is editable, like PowerPoint ---------- */
let S=null,before=null;
function arm(s){
 $$('button.sort',s).forEach(x=>{const d=el('div',x.className);d.dataset.btn='';d.innerHTML=x.innerHTML;x.replaceWith(d)});
 $$('.rk>div',s).forEach(r=>{r.draggable=false;[...r.childNodes].forEach(n=>{if(n.nodeType==3&&n.textContent.trim()){const p=el('span');p.dataset.et='';p.style.cssText='margin:0;display:inline';n.replaceWith(p);p.append(n);p.dataset.ed='';p.contentEditable=true}})});
 const w=document.createTreeWalker(s,NodeFilter.SHOW_TEXT),c=new Set;
 while(w.nextNode()){const n=w.currentNode,p=n.parentElement;if(!n.textContent.trim()||p.closest('button,.rk,.timer,.hd2'))continue;c.add(p)}
 for(const p of c){let t=p;for(let q=p.parentElement;q&&q!=s;q=q.parentElement)if(c.has(q))t=q;t.dataset.ed='';t.contentEditable=true;t.spellcheck=false}}
function serialize(s){const c=s.cloneNode(true);c.classList.remove('on');c.removeAttribute('style');
 $$('.hd2',c).forEach(x=>x.remove());
 $$('[data-ed]',c).forEach(x=>['data-ed','contenteditable','spellcheck'].forEach(a=>x.removeAttribute(a)));
 $$('[data-et]',c).forEach(x=>x.replaceWith(...x.childNodes));
 $$('.rk>div',c).forEach(x=>x.setAttribute('draggable','true'));
 $$('[data-photo]',c).forEach(x=>x.removeAttribute('src'));
 $$('.bars>div',c).forEach(x=>{const u=x.querySelector('u'),v=parseFloat(x.querySelector('span').textContent);if(u&&!isNaN(v))u.style.width=Math.min(100,v*1.8)+'%'});
 $$('[data-btn]',c).forEach(d=>{const x=el('button',d.className);x.innerHTML=d.innerHTML;d.replaceWith(x)});
 return c.outerHTML}
const past=[],future=[];
const state=()=>({M:M.map(x=>({...x})),i});
function record(st=state()){past.push(st);if(past.length>100)past.shift();future.length=0;dirty()}
function dirty(){isDirty=true;G('msg').textContent='Unsaved changes'}
function renderSlide(){const f=G('frame');f.textContent='';S=build(M[i],i);S.classList.add('on');arm(S);
 const box=el('div','sbox editing');box.append(S);f.append(box);G('notes').value=M[i].notes||'';size();status_()}
function size(){const c=G('canvas'),w=Math.max(200,Math.min(c.clientWidth-48,(c.clientHeight-32)*16/9))*zoom;
 const f=G('frame');f.style.width=w+'px';f.style.height=w*9/16+'px';const x=f.firstElementChild;if(x)x.style.transform=`scale(${w/1920})`}
function status_(){G('count').textContent=`Slide ${i+1} of ${M.length}`}
function thumbs(){const T=G('thumbs'),y=T.scrollTop;T.textContent='';
 M.forEach((m,j)=>{const d=el('div','th'+(j==i?' cur':''));d.draggable=true;d.dataset.j=j;d.append(el('small','',j+1),still(m,j));T.append(d)});
 fitMini(T);T.scrollTop=y;if(mode=='sorter')sorter()}
function sorter(){const T=G('sorter');T.textContent='';
 M.forEach((m,j)=>{const d=el('div','th'+(j==i?' cur':''));d.draggable=true;d.dataset.j=j;d.append(still(m,j),el('small','',j+1));T.append(d)});fitMini(T)}
function select(j){i=Math.max(0,Math.min(M.length-1,j));renderSlide();$$('#thumbs .th,#sorter .th').forEach(x=>x.classList.toggle('cur',+x.dataset.j==i));$('#thumbs .cur')?.scrollIntoView({block:'nearest'})}
function refresh(){i=Math.min(i,M.length-1);renderSlide();thumbs()}
function op(a,j=i){
 if(a=='dup'){record();M.splice(j+1,0,{...M[j]});i=j+1;refresh()}
 if(a=='del'){if(M.length<2)return;record();M.splice(j,1);i=Math.min(j,M.length-1);refresh();G('msg').textContent='Slide deleted. Ctrl+Z brings it back.'}
 if(a=='up')move(j,j-1);if(a=='down')move(j,j+1)}
function move(a,z){if(a==z||z<0||z>=M.length)return;record();const [x]=M.splice(a,1);M.splice(z,0,x);i=z;refresh()}
function undo(from,to){const p=from.pop();if(!p)return;to.push(state());M=p.M;i=p.i;refresh();dirty()}
let tt=null;
G('frame').addEventListener('focusin',()=>{before=state()});
G('frame').addEventListener('input',()=>{if(before){record(before);before=null}else dirty();M[i].html=serialize(S);clearTimeout(tt);tt=setTimeout(thumbs,400)});
G('frame').addEventListener('beforeinput',e=>{if(e.inputType.startsWith('format'))e.preventDefault()});
G('frame').addEventListener('paste',e=>{e.preventDefault();document.execCommand('insertText',false,e.clipboardData.getData('text/plain').replace(/\s*\n\s*/g,' '))});
G('frame').addEventListener('drop',e=>e.preventDefault());
G('frame').addEventListener('keydown',e=>{if(e.key=='Enter'){e.preventDefault();document.execCommand('insertLineBreak')}});
G('notes').addEventListener('focus',()=>{before=state()});
G('notes').addEventListener('input',e=>{if(before){record(before);before=null}else dirty();M[i].notes=e.target.value});

for(const id of ['thumbs','sorter']){const T=G(id);let from=null;
 T.addEventListener('click',e=>{const d=e.target.closest('.th');if(d)select(+d.dataset.j)});
 T.addEventListener('dblclick',e=>{if(id=='sorter'&&e.target.closest('.th'))setMode('normal')});
 T.addEventListener('contextmenu',e=>{const d=e.target.closest('.th');if(!d)return;e.preventDefault();select(+d.dataset.j);const m=G('menu');m.style.display='grid';m.style.left=Math.min(e.clientX,innerWidth-180)+'px';m.style.top=Math.min(e.clientY,innerHeight-170)+'px'});
 T.addEventListener('dragstart',e=>{from=+e.target.closest('.th').dataset.j;e.dataTransfer.setData('text/plain','')});
 T.addEventListener('dragover',e=>{if(from==null)return;e.preventDefault();const r=T.getBoundingClientRect();if(e.clientY<r.top+50)T.scrollTop-=14;if(e.clientY>r.bottom-50)T.scrollTop+=14});
 T.addEventListener('drop',e=>{const d=e.target.closest('.th');if(from==null||!d)return;e.preventDefault();move(from,+d.dataset.j);from=null});
 T.addEventListener('dragend',()=>from=null)}
const TPL={
 title:'<section class="s"><h2>Slide title</h2><p>Subtitle or key takeaway</p></section>',
 bullets:'<section class="s"><h2>Key points</h2><ul><li>First point</li><li>Second point</li><li>Third point</li></ul></section>',
 code:'<section class="s"><h2>Code example</h2><pre><code>// Paste or type code here\nconsole.log("Hello, world!");</code></pre></section>',
 cards:'<section class="s"><h2>Quick check</h2><div class="fcs"><div class="fc"><div><div class="fa"><b>Front</b></div><div class="fa bk"><p>Back</p></div></div></div></div></section>'
};
function addSlide(k){record();M.splice(i+1,0,{html:TPL[k]||TPL.title,notes:''});i++;refresh();G('msg').textContent='Slide added'}
G('newmenu').addEventListener('click',e=>{const t=e.target.dataset.t;G('newmenu').style.display='none';if(t)addSlide(t)});
G('menu').addEventListener('click',e=>{const a=e.target.dataset.m;G('menu').style.display='none';if(a)op(a)});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#menu'))G('menu').style.display='none';if(!e.target.closest('#newmenu,[data-a=add]'))G('newmenu').style.display='none'});

function setMode(m){mode=m;app.dataset.mode=m;if(m=='sorter')sorter();else{size();fitMini(G('thumbs'))}}
function setZoom(z){zoom=Math.max(.5,Math.min(2,z));G('zoom').value=zoom*100;G('zl').textContent=Math.round(zoom*100)+'%';size()}
G('zoom').oninput=e=>setZoom(e.target.value/100);

/* ---------- save ---------- */
function fileText(){const json=JSON.stringify({...D,slides:M}).replace(/</g,'\\u003c');
 return '<!DOCTYPE html>\n<html lang="en">'+document.head.outerHTML+'<body><script type="application/json" id="data">'+json+'</scr'+'ipt><script id="appjs">'+G('appjs').textContent+'</scr'+'ipt></body></html>'}
async function save(){const t=fileText();
 try{if(window.showSaveFilePicker){
   if(!handle)handle=await showSaveFilePicker({suggestedName:D.file,types:[{description:'Presentation',accept:{'text/html':['.html']}}]});
   const w=await handle.createWritable();await w.write(t);await w.close();isDirty=false;G('msg').textContent='Saved';return}
 }catch(e){if(e.name=='AbortError')return;handle=null}
 const a=el('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/html'}));a.download=D.file;a.click();isDirty=false;G('msg').textContent='Saved a new copy in Downloads'}
addEventListener('beforeunload',e=>{if(isDirty){e.preventDefault();e.returnValue=''}});

/* ---------- slide show + presenter view ---------- */
const stage=G('stage');let L=[],p=0,k=0,showing=null,aud=null,t0=0,tool=null,ticker=null,num='',mo=null,noteSize=20;
function paint(){L.forEach((s,j)=>s.classList.toggle('on',j==p));
 $$('.bl [data-s]',L[p]).forEach(e=>e.classList.toggle('h',+e.dataset.s>k));
 G('pcount').textContent=`${p+1} of ${L.length}`;G('pnotes').textContent=M[p].notes||'No notes for this slide';
 const nf=G('nextframe');nf.textContent='';if(M[p+1]){nf.append(still(M[p+1],p+1));fitMini(G('pnext'))}else nf.append(el('p','endmsg','End of session'));
 $$('#strip .th').forEach(x=>x.classList.toggle('cur',+x.dataset.j==p));
 if(!G('show').classList.contains('grid'))$('#strip .cur')?.scrollIntoView({block:'nearest',inline:'nearest'});
 clearInk()}
function go(n){p=Math.max(0,Math.min(L.length-1,n));k=0;G('show').classList.remove('grid');paint()}
function nx(){if(k<+(L[p].dataset.steps||0)){k++;paint()}else if(p<L.length-1)go(p+1)}
function pv(){if(k>0){k--;paint()}else if(p>0){p--;k=+(L[p].dataset.steps||0);paint()}}
function fitShow(){const lv=G('live'),r=lv.getBoundingClientRect(),z=Math.min(r.width/1920,r.height/1080);
 G('stagebox').style.transform=`translate(${(r.width-1920*z)/2}px,${(r.height-1080*z)/2}px) scale(${z})`;fitMini(G('pnext'));fitMini(G('strip'))}
function start(from,presenter){document.activeElement?.blur();
 stage.textContent='';L=M.map((m,j)=>{const s=build(m,j);stage.append(s);return s});
 $$('.timer .tb',stage).forEach(t=>{t._o=t.textContent;const r=el('button','tb rs');r.textContent='Reset';t.after(r)});
 showing=presenter?'presenter':'full';G('show').className=showing;tool=null;tools();
 const st=G('strip');st.textContent='';if(presenter)M.forEach((m,j)=>{const d=el('div','th');d.dataset.j=j;d.append(el('small','',j+1),still(m,j));st.append(d)});
 p=from;k=0;paint();
 requestAnimationFrame(()=>{fitShow();paint()});
 t0=Date.now();clearInterval(ticker);ticker=setInterval(clock,500);clock();
 if(presenter)openAudience();else document.documentElement.requestFullscreen?.().catch(()=>{})}
let camStream=null;
function stopCam(){if(camStream){camStream.getTracks().forEach(t=>t.stop());camStream=null}const v=G('cam');v.srcObject=null;v.classList.remove('on');$('#pbar [data-a=cam]')?.classList.remove('act')}
async function toggleCam(){if(camStream){stopCam();return}
 if(!navigator.mediaDevices?.getUserMedia){hint('Camera is not available in this browser.');return}
 try{camStream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});const v=G('cam');v.srcObject=camStream;v.classList.add('on');$('#pbar [data-a=cam]')?.classList.add('act')}
 catch{hint('Camera access was blocked or no camera was found.')}}
(()=>{const v=G('cam');let d=null;
 v.addEventListener('pointerdown',e=>{const r=box.getBoundingClientRect(),vr=v.getBoundingClientRect();d=[e.clientX,e.clientY,vr.left-r.left,vr.top-r.top,r.width/1920];v.setPointerCapture(e.pointerId);e.stopPropagation()});
 v.addEventListener('pointermove',e=>{if(!d)return;const s=d[4];v.style.left=Math.max(20,Math.min(1640,(d[2]+e.clientX-d[0])/s))+'px';v.style.top=Math.max(20,Math.min(800,(d[3]+e.clientY-d[1])/s))+'px';v.style.right='auto';v.style.bottom='auto'});
 v.addEventListener('pointerup',()=>d=null)})();
function end(){if(!showing)return;showing=null;G('show').className='';clearInterval(ticker);stopCam();
 $$('.tb',stage).forEach(t=>clearInterval(t._t));stage.textContent='';
 mo?.disconnect();if(aud&&!aud.closed)aud.close();aud=null;
 if(document.fullscreenElement)document.exitFullscreen();i=p;refresh()}
function clock(){const s=Math.floor((Date.now()-t0)/1000),h=Math.floor(s/3600);G('clock').textContent=(h?h+':':'')+String(Math.floor(s/60)%60).padStart(2,'0')+':'+String(s%60).padStart(2,'0')}
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&showing=='full')end();else if(showing)setTimeout(fitShow,60)});

async function openAudience(){let f='width=1100,height=650';
 try{if(window.getScreenDetails){const d=await getScreenDetails(),o=d.screens.find(s=>s!==d.currentScreen);if(o)f=`left=${o.availLeft},top=${o.availTop},width=${o.availWidth},height=${o.availHeight}`}}catch{}
 aud=window.open('','workshop_audience','popup,'+f);
 if(!aud){hint('The audience window was blocked. Allow pop-ups for this file, then click Presenter view again.');return}
 const d=aud.document;d.open();d.write('<!DOCTYPE html><html><head><title>Audience view</title></head><body class="aud"><div id="show" class="full"><div id="live"><div id="stagebox"><div id="stage"></div><canvas id="ink" width="1920" height="1080"></canvas><div id="dot"></div><div id="blk"></div></div></div></div><div id="gofs">Move this window to the projector, then click here for full screen</div></body></html>');d.close();
 $$('style',document.head).forEach(s=>d.head.append(d.importNode(s,true)));
 const fit=()=>{const z=Math.min(aud.innerWidth/1920,aud.innerHeight/1080);d.getElementById('stagebox').style.transform=`translate(${(aud.innerWidth-1920*z)/2}px,${(aud.innerHeight-1080*z)/2}px) scale(${z})`};
 aud.addEventListener('resize',fit);fit();
 const g=d.getElementById('gofs');g.onclick=e=>{e.stopPropagation();d.documentElement.requestFullscreen().catch(()=>{})};
 d.addEventListener('fullscreenchange',()=>{g.style.display=d.fullscreenElement?'none':'block';setTimeout(fit,60)});
 const as=d.getElementById('stage');for(const s of L)as.append(d.importNode(s,true));
 d.addEventListener('keydown',keys);
 /* clicks on the projector window act on the real slide */
 as.addEventListener('click',e=>{const path=[];for(let n=e.target;n!=as;n=n.parentElement)path.unshift([...n.parentElement.children].indexOf(n));
  let t=stage;for(const x of path){t=t&&t.children[x]}t?.dispatchEvent(new MouseEvent('click',{bubbles:true}))});
 mo=new MutationObserver(sync);mo.observe(stage,{subtree:true,attributes:true,childList:true,characterData:true});sync();
 hint('Presenter view is on. If the audience window is on this screen, drag it to the projector and click its full screen button. (Windows key + P should be set to Extend.)')}
function same(a,z){
 if(a.nodeType==3){if(z.data!==a.data)z.data=a.data;return}
 if(a.nodeType!=1)return;
 for(const at of a.attributes)if(z.getAttribute(at.name)!==at.value)z.setAttribute(at.name,at.value);
 for(const at of [...z.attributes])if(!a.hasAttribute(at.name))z.removeAttribute(at.name);
 const x=a.childNodes,y=z.childNodes;
 if(x.length==y.length&&[...x].every((n,j)=>n.nodeName==y[j].nodeName))for(let j=0;j<x.length;j++)same(x[j],y[j]);
 else z.replaceChildren(...[...x].map(n=>z.ownerDocument.importNode(n,true)))}
function sync(){if(!aud||aud.closed)return;const as=aud.document.getElementById('stage');L.forEach((s,j)=>same(s,as.children[j]))}
function hint(t){const h=G('hint');h.textContent=t;h.classList.add('on');clearTimeout(h._t);h._t=setTimeout(()=>h.classList.remove('on'),9000)}
function docs(){const a=[document];if(aud&&!aud.closed)a.push(aud.document);return a}
function clearInk(){docs().forEach(d=>d.getElementById('ink')?.getContext('2d').clearRect(0,0,1920,1080))}
function tools(){G('show').classList.toggle('pen',tool=='pen');G('show').classList.toggle('laser',tool=='laser');
 $$('#pbar [data-a=pen],#pbar [data-a=laser]').forEach(x=>x.classList.toggle('act',x.dataset.a==tool));
 docs().forEach(d=>{const t=d.getElementById('dot');if(t)t.style.display='none'})}
function black(){docs().forEach(d=>d.getElementById('blk')?.classList.toggle('on'))}
let last=null;
const box=G('stagebox');
function pos(e){const r=box.getBoundingClientRect();return[(e.clientX-r.left)/r.width*1920,(e.clientY-r.top)/r.height*1080]}
box.addEventListener('pointerdown',e=>{if(tool=='pen'){last=pos(e);box.setPointerCapture(e.pointerId)}});
box.addEventListener('pointerup',()=>last=null);
box.addEventListener('pointermove',e=>{if(!tool)return;const [x,y]=pos(e);
 if(tool=='laser')docs().forEach(d=>{const t=d.getElementById('dot');t.style.display='block';t.style.left=x+'px';t.style.top=y+'px'});
 if(tool=='pen'&&last){docs().forEach(d=>{const c=d.getElementById('ink').getContext('2d');c.strokeStyle='#D7263D';c.lineWidth=6;c.lineCap='round';c.beginPath();c.moveTo(...last);c.lineTo(x,y);c.stroke()});last=[x,y]}});

stage.addEventListener('click',e=>{if(!showing||tool)return;
 const hb=e.target.closest('.bl .h');if(hb){k=+hb.dataset.s;paint();return}
 const x=e.target.closest('button,.fc');
 if(!x){if(showing=='full'&&!e.target.closest('.rk,.myth,.fcs,.sorts,.timer'))nx();return}
 if(x.matches('.fc,.sort'))x.classList.toggle('f');
 else if(x.matches('.rv')){const m=x.parentElement;m.classList.add('open');const a=$('.ans b',m),c=a?a.textContent.replace('.','').trim():'';$$('.vote button',m).forEach(y=>{if(y.textContent.trim()==c)y.classList.add('ok');else if(y.classList.contains('sel'))y.classList.add('no')})}
 else if(x.matches('.vote button')){if(x.closest('.myth.open'))return;$$('button',x.parentElement).forEach(y=>y.classList.toggle('sel',y==x))}
 else if(x.dataset.mv){const r=x.closest('.rk>div');if(x.dataset.mv<0)r.previousElementSibling?.before(r);else r.nextElementSibling?.after(r)}
 else if(x.matches('.rs')){const t=$('.tb:not(.rs)',x.parentElement);clearInterval(t._t);t._t=null;t._l=null;t.classList.remove('end','run');t.textContent=t._o}
 else if(x.matches('.tb')){if(x._t){clearInterval(x._t);x._t=null;x.classList.remove('run');return}x.classList.add('run');
  if(!x._l)x._l=+x.parentElement.dataset.s;x.classList.remove('end');const e_=Date.now()+x._l*1000;
  const tick=()=>{x._l=Math.max(0,Math.round((e_-Date.now())/1000));x.textContent=Math.floor(x._l/60)+':'+String(x._l%60).padStart(2,'0');if(!x._l){clearInterval(x._t);x._t=null;x.textContent='Time';x.classList.remove('run');x.classList.add('end')}};
  tick();x._t=setInterval(tick,250)}
 x.blur&&x.blur()});
let dr=null;
stage.addEventListener('dragstart',e=>{const t=e.target.closest&&e.target.closest('.rk>div');if(t){dr=t;dr.classList.add('d');e.dataTransfer.setData('text/plain','')}});
stage.addEventListener('dragend',()=>{dr&&dr.classList.remove('d');dr=null});
stage.addEventListener('dragover',e=>{if(!dr)return;e.preventDefault();const t=e.target.closest('.rk>div');if(!t||t==dr||t.parentElement!=dr.parentElement)return;const a=[...t.parentElement.children];if(a.indexOf(dr)<a.indexOf(t))t.after(dr);else t.before(dr)});

G('strip').addEventListener('click',e=>{const d=e.target.closest('.th');if(d)go(+d.dataset.j)});
G('clock').onclick=()=>{t0=Date.now();clock()};

const acts={save,undo:()=>undo(past,future),redo:()=>undo(future,past),dup:()=>op('dup'),del:()=>op('del'),
 add:()=>{const m=G('newmenu'),r=$('[data-a=add]').getBoundingClientRect();m.style.display=m.style.display=='grid'?'none':'grid';m.style.left=r.left+'px';m.style.top=r.bottom+4+'px'},
 start:()=>start(0,false),current:()=>start(i,false),presenter:()=>start(i,true),
 rail:()=>{app.classList.toggle('norail');size()},notes:()=>{notesOn=!notesOn;app.classList.toggle('nonotes',!notesOn);size()},
 normal:()=>setMode('normal'),sorter:()=>setMode('sorter'),zin:()=>setZoom(zoom+.1),zout:()=>setZoom(zoom-.1),fit:()=>setZoom(1),
 nx,pv,end,black,cam:toggleCam,pgrid:()=>{G('show').classList.toggle('grid');fitMini(G('strip'))},
 pen:()=>{tool=tool=='pen'?null:'pen';tools()},laser:()=>{tool=tool=='laser'?null:'laser';tools()},
 bigger:()=>{noteSize=Math.min(48,noteSize+3);G('pnotes').style.fontSize=noteSize+'px'},smaller:()=>{noteSize=Math.max(14,noteSize-3);G('pnotes').style.fontSize=noteSize+'px'}};
app.addEventListener('click',e=>{const x=e.target.closest('[data-a]');if(x){acts[x.dataset.a]?.();x.blur()}});
function keys(e){const c=e.ctrlKey||e.metaKey;
 if(c&&e.key.toLowerCase()=='s'){e.preventDefault();save();return}
 if(e.key=='F5'){e.preventDefault();if(!showing)start(e.shiftKey||e.altKey?i:0,e.altKey);return}
 if(showing){
  if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();nx()}
  else if(e.key=='Enter'){e.preventDefault();if(num){go(+num-1);num=''}else nx()}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();pv()}
  else if(/^\d$/.test(e.key)){num+=e.key}
  else if(e.key=='Home')go(0);else if(e.key=='End')go(L.length-1);
  else if(e.key=='b'||e.key=='B'||e.key=='.')black();
  else if(e.key=='g'||e.key=='G')acts.pgrid();
  else if(e.key=='Escape')end();
  return}
 const typing=e.target.closest&&e.target.closest('[contenteditable],textarea');
 if(e.key=='Escape'&&typing){typing.blur();return}
 if(c&&!typing&&e.key.toLowerCase()=='z'){e.preventDefault();undo(e.shiftKey?future:past,e.shiftKey?past:future)}
 else if(c&&!typing&&e.key.toLowerCase()=='y'){e.preventDefault();undo(future,past)}
 else if(!typing&&['ArrowDown','PageDown'].includes(e.key)){e.preventDefault();select(i+1)}
 else if(!typing&&['ArrowUp','PageUp'].includes(e.key)){e.preventDefault();select(i-1)}
 else if(!typing&&e.key=='Delete')op('del')}
document.addEventListener('keydown',keys);
addEventListener('resize',()=>{size();fitMini(G('thumbs'));fitMini(G('sorter'));if(showing)fitShow()});
app.dataset.mode='normal';renderSlide();thumbs();
})();
