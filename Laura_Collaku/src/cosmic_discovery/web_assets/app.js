'use strict';
const $=id=>document.getElementById(id),token=document.querySelector('meta[name=local-token]').content;
let selected=null,edition='v3',book=null,page=0,busy=false,lastStatus='idle',lastRun=null,requestVersion=0,polling=false,revealItem=null;
const shownReveals=new Set();
const knownTiers=['rare','epic','mythic','cosmic'];
function rarityClass(item){const tier=String(item.rarity||'rare').toLowerCase();return knownTiers.includes(tier)?tier:'rare'}
function provisional(item){return String(item.rarity_source||'').startsWith('provisional')}
// RARITY_ANIMATION_V2: timings in milliseconds, including settling.
const RARITY_ANIMATIONS=Object.freeze({
 rare:{total:1300,charge:600,flip:450,particles:12,rings:1},
 epic:{total:2400,charge:1450,flip:600,particles:20,rings:2},
 mythic:{total:3700,charge:2450,flip:800,particles:30,rings:3},
 cosmic:{total:5100,charge:3300,flip:1000,particles:48,rings:3}
});

// COSMIC_SOUND_V1 — original synthesized effects, entirely local.
const cosmicSound=(()=>{
 let ctx=null,master=null,group=null,serial=0,volume=.36,enabled=true;
 try{const saved=localStorage.getItem('cosmic-sound-volume');if(saved!==null&&Number.isFinite(Number(saved)))volume=Math.max(0,Math.min(1,Number(saved)));enabled=localStorage.getItem('cosmic-sound-enabled')!=='false'}catch(_){}
 function unlock(){
  if(!enabled)return;
  try{if(!ctx){const Audio=window.AudioContext||window.webkitAudioContext;if(!Audio)return;ctx=new Audio();master=ctx.createGain();master.gain.value=volume*.55;const limiter=ctx.createDynamicsCompressor();master.connect(limiter);limiter.connect(ctx.destination)}if(ctx.state==='suspended')ctx.resume().catch(()=>{})}catch(_){}
 }
 function stop(){serial++;if(!group||!ctx)return;const old=group;group=null;try{const t=ctx.currentTime;old.gain.gain.cancelScheduledValues(t);old.gain.gain.setTargetAtTime(0,t,.012);for(const n of old.nodes){try{n.stop(t+.06)}catch(_){}}setTimeout(()=>{try{old.gain.disconnect()}catch(_){}},120)}catch(_){} }
 function play(tier,p){
  stop();if(!enabled||!ctx)return;
  if(ctx.state==='suspended'){const expected=serial;ctx.resume().then(()=>{if(serial===expected&&enabled&&ctx.state==='running')play(tier,p)}).catch(()=>{});return}
  if(ctx.state!=='running')return;
  try{
   const start=ctx.currentTime+.015,flip=p.charge/1000,duration=p.total/1000;
   const g={gain:ctx.createGain(),nodes:[]};group=g;g.gain.connect(master);g.gain.gain.value=1;
   function tone(at,len,f1,f2,amp,type='sine'){
    len=Math.min(len,duration-at-.025);if(len<.04)return;
    const o=ctx.createOscillator(),v=ctx.createGain(),t=start+at;
    o.type=type;o.frequency.setValueAtTime(f1,t);o.frequency.exponentialRampToValueAtTime(f2,t+len);
    v.gain.setValueAtTime(.0001,t);v.gain.exponentialRampToValueAtTime(amp,t+Math.min(.07,len*.25));v.gain.exponentialRampToValueAtTime(.0001,t+len);
    o.connect(v);v.connect(g.gain);g.nodes.push(o);o.start(t);o.stop(t+len+.005);
   }
   function air(at,len,from,to,amp){
    len=Math.min(len,duration-at-.025);if(len<.04)return;
    const n=ctx.createBufferSource(),b=ctx.createBuffer(1,Math.ceil(ctx.sampleRate*len),ctx.sampleRate),a=b.getChannelData(0);
    for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1;
    n.buffer=b;const filter=ctx.createBiquadFilter(),v=ctx.createGain(),t=start+at;filter.type='bandpass';filter.Q.value=.8;filter.frequency.setValueAtTime(from,t);filter.frequency.exponentialRampToValueAtTime(to,t+len);
    v.gain.setValueAtTime(.0001,t);v.gain.exponentialRampToValueAtTime(amp,t+len*.35);v.gain.exponentialRampToValueAtTime(.0001,t+len);n.connect(filter);filter.connect(v);v.connect(g.gain);g.nodes.push(n);n.start(t);n.stop(t+len);
   }
   const bell=(at,f,amp=.13,len=.55)=>{tone(at,len,f,f*.999,amp);tone(at,len*.65,f*2.01,f*2,.035)};
   if(tier==='rare'){
    tone(.04,.48,280,620,.07);bell(flip,784,.15,.65);bell(flip+.11,1174,.08,.46);
   }else if(tier==='epic'){
    air(.08,flip-.1,350,2400,.08);tone(.08,flip-.07,146,440,.09,'triangle');
    [392,494,659].forEach((f,i)=>bell(.35+i*.24,f,.07,.63));
    [523,659,784,1047].forEach((f,i)=>bell(flip+i*.10,f,.10,.72));
   }else if(tier==='mythic'){
    tone(.03,flip-.06,60,103,.17,'triangle');air(.12,flip-.12,140,1700,.12);
    for(let i=0;i<4;i++){const t=.35+i*.48;tone(t,.24,100,47,.17)}
    tone(flip,.75,125,39,.32);air(flip,.63,1600,180,.21);
    [196,294,392].forEach((f,i)=>tone(flip+.09+i*.07,1.05,f,f,.105,'triangle'));
   }else if(tier==='cosmic'){
    tone(.04,flip-.04,55,110,.12);tone(.20,flip-.20,164,330,.08,'triangle');air(.05,flip-.05,180,3600,.10);
    [330,440,554,659,831,1109].forEach((f,i)=>bell(.32+i*.42,f,.065,.85));
    air(flip,.9,2200,320,.15);tone(flip,1.15,105,43,.23);
    [220,330,440,554,659].forEach((f,i)=>tone(flip+i*.065,1.55,f,f,.085,'triangle'));
    [880,1109,1319,1760].forEach((f,i)=>bell(flip+.28+i*.15,f,.065,.78));
   }
  }catch(_){stop()}
 }
 function save(){try{localStorage.setItem('cosmic-sound-enabled',String(enabled));localStorage.setItem('cosmic-sound-volume',String(volume))}catch(_){} }
 function install(){
  const wrap=el('div',null,'sound-controls');wrap.style.cssText='display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;margin:15px auto 0';
  const label=el('label');label.style.cssText='display:flex;gap:6px;align-items:center';const checkbox=el('input');checkbox.type='checkbox';checkbox.id='cosmic-sound-toggle';checkbox.checked=enabled;label.append(checkbox,document.createTextNode('Summon sound effects'));
  const volLabel=el('label');volLabel.style.cssText='display:flex;gap:6px;align-items:center';const range=el('input');range.type='range';range.id='cosmic-sound-volume';range.min='0';range.max='100';range.value=String(Math.round(volume*100));range.setAttribute('aria-label','Sound effects volume');volLabel.append(document.createTextNode('Volume'),range);
  checkbox.onchange=()=>{enabled=checkbox.checked;if(!enabled)stop();else unlock();save()};range.oninput=()=>{volume=Number(range.value)/100;if(master&&ctx)master.gain.setTargetAtTime(volume*.55,ctx.currentTime,.03);save()};
  wrap.append(label,volLabel);$('summon').closest('.hero').append(wrap);
  // Capture the real gesture before the summon/preview handlers run.
  document.addEventListener('click',e=>{if(e.target instanceof Element&&e.target.closest('#summon, .animation-preview button, #cosmic-sound-toggle'))unlock()},true);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 }
 return {install,play,stop};
})();

let rvTimer=null,rvFlip=null,rvSerial=0;
function rvCleanup(){cosmicSound.stop();clearTimeout(rvTimer);rvTimer=null;if(rvFlip){rvFlip.cancel();rvFlip=null;}rvSerial++;}
function rvFinish(){rvCleanup();const d=$('reveal');if(!d.open)return;d.classList.add('rv-finished');$('rv-front').setAttribute('aria-hidden','false');$('rv-actions').hidden=false;$('rv-skip').hidden=true;$('reveal-heading').textContent='Discovery revealed';$('reveal-open').hidden=!!revealItem?.preview;$('reveal-note').textContent=revealItem?.preview?'Animation preview only · nothing added to your collection.':provisional(revealItem)?'Provisional rarity · original rule unavailable.':'Added to your celestial collection.';$(revealItem?.preview?'reveal-close':'reveal-open').focus({preventScroll:true});}
function reveal(item){
 if(!item.preview){if(shownReveals.has(item.id))return;shownReveals.add(item.id);}
 const d=$('reveal');if(d.open)d.close();rvCleanup();revealItem=item;
 const tier=rarityClass(item),p=RARITY_ANIMATIONS[tier];
 d.className='reveal-v2 tier-'+tier;
 d.style.setProperty('--rv-total',p.total+'ms');d.style.setProperty('--rv-charge',p.charge+'ms');d.style.setProperty('--rv-flip',p.flip+'ms');
 const label=String(item.rarity||'Rare')+(provisional(item)?' · provisional':'');
 $('reveal-tier').textContent=label;$('rv-card-tier').textContent=label;$('reveal-name').textContent=item.name;
 $('rv-symbol').replaceChildren(skyCardImage(item,true));$('rv-type').textContent=String(item.profile||'').replaceAll('_',' ')+' · '+String(item.type||'Unclassified');
 $('rv-refs').textContent=item.preview?'Fictional test card · no research':item.references==null?'Reference count unavailable':item.references+' scientific references';
 $('reveal-heading').textContent={rare:'Stellar signal detected',epic:'Vortex signature detected',mythic:'Mythic energy detected',cosmic:'Cosmic alignment detected'}[tier];
 $('reveal-note').textContent=item.preview?'Preview mode · no research or generation…':'Summoning your discovery…';$('reveal-open').hidden=!!item.preview;$('rv-front').setAttribute('aria-hidden','true');$('rv-actions').hidden=true;$('rv-skip').hidden=false;
 const particles=$('reveal-particles');particles.replaceChildren();
 for(let i=0;i<p.particles;i++){const dot=el('i',null,'rv-particle');dot.style.setProperty('--a',`${360*i/p.particles}deg`);dot.style.setProperty('--r',`${95+(i%5)*15}px`);dot.style.setProperty('--d',`${(i%7)*25}ms`);dot.style.setProperty('--s',`${2+(i%3)}px`);particles.append(dot);}
 d.showModal();
 if(window.matchMedia('(prefers-reduced-motion: reduce)').matches||typeof $('rv-card').animate!=='function'){rvFinish();return;}
 cosmicSound.play(tier,p);
 const start=p.charge/p.total,end=(p.charge+p.flip)/p.total;
 rvFlip=$('rv-card').animate([
 {transform:'translateY(25px) rotateY(0deg) scale(.78)',opacity:0,offset:0,easing:'ease-out'},
 {transform:'translateY(-8px) rotateY(0deg) scale(1)',opacity:1,offset:start*.7,easing:'ease-in-out'},
 {transform:'translateY(-4px) rotateY(0deg) scale(1)',opacity:1,offset:start,easing:'cubic-bezier(.42,0,.2,1)'},
 {transform:'translateY(-4px) rotateY(180deg) scale(1)',opacity:1,offset:end,easing:'ease-out'},
 {transform:'translateY(0) rotateY(180deg) scale(1)',opacity:1,offset:1}
 ],{duration:p.total,fill:'both'});
 const serial=rvSerial;rvTimer=setTimeout(()=>{if(serial===rvSerial)rvFinish();},p.total);
}
$('rv-skip').onclick=rvFinish;
$('reveal').addEventListener('close',()=>{if(!$('reveal').open)rvCleanup();});
$('reveal-close').onclick=()=>$('reveal').close();$('reveal-open').onclick=()=>{const item=revealItem;$('reveal').close();if(item&&!item.preview)openBook(item.id,item.completed||!item.legacy?'v3':'legacy',0).catch(error)};
function el(tag,text,cls){const node=document.createElement(tag);if(text!=null)node.textContent=text;if(cls)node.className=cls;return node}
async function api(url,data){const res=await fetch(url,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Local-Token':token},body:JSON.stringify(data)});const body=await res.json();if(!res.ok)throw Error(body.error||'Request failed');return body}
function error(e){$('error').textContent=e.message;$('error').hidden=false;setTimeout(()=>$('error').hidden=true,7000)}
function symbol(profile){if(/binary/.test(profile))return '◉◉';if(/galaxy|quasar/.test(profile))return '◎';if(/black/.test(profile))return '◉';if(/planet/.test(profile))return '◌';return '✶'}

// CARD_SKY_IMAGES_V1: optical field cutout, not a resolved portrait.
function skyCardImage(item, isReveal=false){
  const wrap=el('div',null,'cd-sky-image'+(isReveal?' cd-sky-reveal':''));
  const fallback=el('span',symbol(String(item.profile||'')),'cd-sky-symbol');
  fallback.setAttribute('aria-hidden','true');
  const credit=el('small','Decorative symbol','cd-sky-credit');
  wrap.append(fallback,credit);
  if(item.ra==null||item.dec==null||String(item.ra).trim()===''||String(item.dec).trim()==='')return wrap;
  const ra=Number(item.ra),dec=Number(item.dec);
  if(!Number.isFinite(ra)||!Number.isFinite(dec)||ra<0||ra>=360||dec< -90||dec>90)return wrap;
  const profile=String(item.profile||'').toLowerCase();
  const fov=/cluster|nebula|remnant/.test(profile)?0.5:/galaxy/.test(profile)?0.2:0.08;
  const params=new URLSearchParams({hips:'CDS/P/DSS2/color',width:'400',height:'400',ra:String(ra),dec:String(dec),fov:String(fov),projection:'TAN',coordsys:'icrs',format:'jpg'});
  const image=document.createElement('img');
  image.alt='DSS2 optical sky field centered on '+String(item.name||'the catalogue coordinates')+'; individual components may not be resolved';
  image.width=400;image.height=400;image.decoding='async';image.loading=isReveal?'eager':'lazy';image.referrerPolicy='no-referrer';image.hidden=true;
  image.addEventListener('load',()=>{image.hidden=false;fallback.hidden=true;credit.textContent='DSS2 colour • CDS HiPS2FITS';},{once:true});
  image.addEventListener('error',()=>{image.remove();fallback.hidden=false;credit.textContent='Sky image unavailable • symbol';},{once:true});
  wrap.insertBefore(image,credit);
  image.src='https://alasky.cds.unistra.fr/hips-image-services/hips2fits?'+params.toString();
  return wrap;
}

async function refresh(){const items=await api('/api/collection');$('count').textContent=items.length+' discovered';$('cards').replaceChildren();if(!items.length)$('cards').append(el('p','Your collection is empty. Summon a real astronomical object to begin.','muted'));for(const item of items){const card=el('button',null,'card tier-'+rarityClass(item));card.append(el('div',item.rarity+(provisional(item)?' · provisional':''),'rarity-label'),skyCardImage(item),el('div',item.profile.replaceAll('_',' ')+' · '+item.type,'tag'),el('h3',item.name));const facts=el('dl');for(const [label,value] of [['References',item.references??'Not available'],['V3 chapters',`${item.completed} / ${item.planned}`],['Earlier draft',item.legacy?`${item.legacy} chapters`:'None']]){facts.append(el('dt',label),el('dd',value))}card.append(facts,el('div','Open field guide →','tag'));card.onclick=()=>openBook(item.id,item.completed||!item.legacy?'v3':'legacy',0).catch(error);$('cards').append(card)}return items}
async function openBook(id,which,index=0,scroll=true){const v=++requestVersion;const b=await api('/api/book?id='+encodeURIComponent(id)+'&edition='+encodeURIComponent(which));if(v!==requestVersion)return;selected=id;edition=which;book=b;page=Math.max(0,Math.min(index,b.pages.length-1));$('reader').hidden=false;$('object-title').textContent=b.info.name;$('notice').textContent=which==='legacy'?'Earlier V2 draft · partial encyclopaedia, not independently verified.':'Educational V3 · '+b.info.completed+' of '+b.info.planned+' chapters written. All generated content remains a scientific draft.';$('editions').replaceChildren();for(const [key,label,available] of [['v3','Educational V3',b.info.planned],['legacy','Earlier V2 draft',b.info.legacy]]){if(!available)continue;const button=el('button',label,key===which?'selected':'');button.onclick=()=>openBook(id,key).catch(error);$('editions').append(button)}$('toc').replaceChildren();for(const t of b.toc){const btn=el('button',t.title+(t.written?'':' · planned'));btn.onclick=()=>{page=t.page;showPage()};$('toc').append(btn)}$('sources').replaceChildren();for(const r of b.info.research){$('sources').append(el('p',`${r.source_id}: ${r.title} — ${r.status}${r.doi?' · DOI '+r.doi:''}`))}$('writebox').hidden=which!=='v3'||!b.info.planned||b.info.completed===b.info.planned||b.info.profile==='unknown';$('confirm').checked=false;showPage();controls();if(scroll)$('reader').scrollIntoView({behavior:'smooth'})}
function showPage(){if(!book)return;const p=book.pages[page];$('paper').classList.remove('turn');if(window.MathJax?.typesetClear)window.MathJax.typesetClear([$('paper')]);$('paper').replaceChildren();if(!p){$('paper').append(el('p','No book pages have been saved yet.'))}else{const title=el('h2',p.chapter);$('paper').append(title);const content=el('div');content.innerHTML=p.html;$('paper').append(content)}$('pagecount').textContent=book.pages.length?`${page+1} / ${book.pages.length}`:'0 / 0';$('prev').disabled=page===0;$('next').disabled=page>=book.pages.length-1;[...$('toc').children].forEach((e,i)=>e.classList.toggle('active',page>=book.toc[i].page&&(i===book.toc.length-1||page<book.toc[i+1].page)));void $('paper').offsetWidth;$('paper').classList.add('turn');if(window.MathJax?.typesetPromise)window.MathJax.typesetPromise([$('paper')]).catch(()=>{});}
function controls(){$('summon').disabled=busy;$('write').disabled=busy||!$('confirm').checked;$('stop').disabled=!busy}
async function action(url,data){try{busy=true;controls();const result=await api(url,data);if(url==='/api/write')writingScreenStart(result.run||data.run,book?.info);if(url==='/api/summon'&&result.run){lastRun=result.run;lastStatus='running'}await poll()}catch(e){busy=false;controls();error(e)}}
async function poll(){if(polling)return;polling=true;try{const s=await api('/api/status');busy=['running','stopping'].includes(s.status);controls();$('progress').hidden=s.status==='idle';$('status').textContent=s.status==='running'?(s.mode==='writing'?'Writing educational chapters…':'Searching the sky and collecting scientific evidence…'):s.status==='finished'?'Run finished. Open your collection to inspect saved results.':s.status==='failed'?'Run failed. Check the research log.':s.status==='stopping'?'Stopping…':'Run stopped. Completed files remain saved.';$('log').textContent=s.logs.join('\n');await writingScreenUpdate(s);if(s.status!==lastStatus||s.run!==lastRun){const items=await refresh();if(!busy&&selected&&s.run===selected)await openBook(selected,edition,page,false);if(s.status==='finished'&&s.mode==='research'&&s.run&&s.run.startsWith('summon_')&&(lastStatus==='running'||lastStatus==='stopping'||lastRun===s.run)){const item=items.find(x=>x.id===s.run);if(item)reveal(item)}lastStatus=s.status;lastRun=s.run}}catch(e){error(e)}finally{polling=false}}
$('summon').onclick=()=>action('/api/summon',{});$('stop').onclick=()=>action('/api/stop',{});$('confirm').onchange=controls;$('write').onclick=()=>{const budget=Number($('budget').value);if(!Number.isFinite(budget)||budget<=0||budget>5)return error(Error('Enter an allowance above $0 and at most $5.'));if($('confirm').checked&&window.confirm(`Authorize paid generation for this discovery with a total local allowance of $${budget.toFixed(2)}?`))action('/api/write',{run:selected,budget,confirm:true})};$('prev').onclick=()=>{if(page>0){page--;showPage()}};$('next').onclick=()=>{if(book&&page<book.pages.length-1){page++;showPage()}};$('close').onclick=()=>{requestVersion++;selected=null;book=null;$('reader').hidden=true};$('paper').addEventListener('keydown',e=>{if(e.key==='ArrowRight')$('next').click();if(e.key==='ArrowLeft')$('prev').click()});
// WRITING_SCREEN_V1
let writingRun=null, writingItem=null, writingDismissed=null;
function writingScreenStart(run, info=null){
  if(!run)return;
  if(writingRun===run && $('writing-screen').open)return;
  writingRun=run;writingItem=info;writingDismissed=null;
  // Invalidate any outstanding reader fetch; keep its content out of view.
  requestVersion++;selected=null;book=null;$('reader').hidden=true;
  const dialog=$('writing-screen');dialog.classList.remove('writing-ended');
  $('writing-heading').textContent='Inscribing your encyclopaedia';
  $('writing-object').textContent=info?.name||'Your celestial discovery';
  $('writing-message').textContent='Preparing the scientific chapters…';
  $('writing-count').textContent='Checking saved chapters…';
  $('writing-progress').removeAttribute('value');$('writing-log').textContent='';
  $('writing-stop').hidden=false;$('writing-stop').disabled=false;
  $('writing-open').hidden=true;$('writing-return').hidden=true;
  if(!dialog.open)dialog.showModal();
}
function writingScreenClose(){
  writingDismissed=writingRun;writingRun=null;writingItem=null;
  if($('writing-screen').open)$('writing-screen').close();
}
async function writingScreenUpdate(s){
  if(s.mode!=='writing'||!s.run)return;
  const active=['running','stopping'].includes(s.status);
  if(active){if(writingRun!==s.run||!$('writing-screen').open)writingScreenStart(s.run);}
  else if(writingRun!==s.run||!$('writing-screen').open||writingDismissed===s.run)return;
  if(writingRun!==s.run)return;
  $('writing-log').textContent=(s.logs||[]).join('\n');
  let item=null;
  try{const items=await api('/api/collection');item=items.find(x=>x.id===s.run)||null;}catch(e){/* status remains visible even if progress cannot be read */}
  if(writingRun!==s.run||!$('writing-screen').open)return;
  if(item)writingItem=item;
  const info=item||writingItem;
  const n=Number(info?.completed),total=Number(info?.planned);
  const valid=Number.isInteger(n)&&Number.isInteger(total)&&total>0&&n>=0&&n<=total;
  const bar=$('writing-progress');
  if(valid){bar.max=total;bar.value=n;$('writing-count').textContent=`${n} of ${total} chapters saved${item?'':' (last known)'}`;}
  else{bar.removeAttribute('value');$('writing-count').textContent='Saved chapter count unavailable';}
  if(info?.name)$('writing-object').textContent=info.name;
  if(active){
    $('writing-message').textContent=s.status==='stopping'?'Stopping safely…':valid&&n===total?'All chapters saved. Finalising the run…':'Researching and writing the scientific chapters…';
    $('writing-stop').disabled=s.status==='stopping';return;
  }
  $('writing-screen').classList.add('writing-ended');
  $('writing-stop').hidden=true;$('writing-return').hidden=false;
  const complete=s.status==='finished'&&!!item&&valid&&n===total;
  $('writing-heading').textContent=complete?'Your field guide awaits':s.status==='failed'?'Writing interrupted':s.status==='stopped'?'Writing stopped':'Writing session ended';
  $('writing-message').textContent=complete?'All planned chapters are saved. The encyclopaedia remains a scientific draft.':s.status==='failed'?'The writer reported an error. Saved chapters are preserved; inspect Scientific activity.':s.status==='stopped'?'Completed chapters are preserved. You can resume later.':'The run ended before a complete book could be confirmed. Check the activity log for a budget limit or other reason.';
  $('writing-open').textContent=complete?'Open field guide':'View saved draft';
  $('writing-open').hidden=!(valid&&n>0);
}
$('writing-stop').onclick=()=>{ $('writing-stop').disabled=true; action('/api/stop',{}); };
$('writing-return').onclick=()=>{writingScreenClose();refresh().catch(error);};
$('writing-open').onclick=()=>{const id=writingRun;writingScreenClose();if(id)openBook(id,'v3',0).catch(error);};
$('writing-screen').addEventListener('cancel',e=>{e.preventDefault();if(!$('writing-return').hidden)writingScreenClose();});

refresh().catch(error);poll();setInterval(poll,2500);controls();



cosmicSound.install();
