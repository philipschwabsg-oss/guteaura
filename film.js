// Videos: am Handy aufklappen, am Computer gross öffnen. Ohne JavaScript öffnet der Link die Videodatei.
{
const $$=(s,o=document)=>[...o.querySelectorAll(s)],zaehl=s=>window.gtag?.('event','video_start',{video:s});
const video=a=>{const v=document.createElement('video');Object.assign(v,{controls:true,playsInline:true,preload:'auto',poster:a.querySelector('img').src,src:a.href});v.setAttribute('aria-label','Video: '+a.dataset.titel);v.style.aspectRatio='9/16';return v};
const los=v=>v.play().catch(()=>{});
let D,liste=[],nr=0,her;
const zeig=n=>{nr=(n+liste.length)%liste.length;const a=liste[nr],v=video(a);D.querySelector('.leinwand').replaceChildren(v);D.querySelector('h2').textContent=a.dataset.titel;const l=D.querySelector('.knopf');l.hidden=!a.dataset.meldung;l.href=a.dataset.meldung||'#';D.querySelector('.stand').textContent=a.dataset.stand;$$('.blatt',D).forEach(b=>b.hidden=liste.length<2);los(v);zaehl(a.dataset.titel)};
const bau=()=>{D=document.createElement('dialog');D.className='kino';D.setAttribute('aria-labelledby','kinotitel');
D.innerHTML='<button type="button" class="rund zu" aria-label="Video schliessen"><svg viewBox="0 0 24 24"><path d="M5 5 19 19M19 5 5 19"/></svg></button><button type="button" class="rund blatt vor" aria-label="Vorheriges Video"><svg viewBox="0 0 24 24"><path d="m15 4-8 8 8 8"/></svg></button><div class="leinwand"></div><div class="dazu"><p class="stand"></p><h2 id="kinotitel"></h2><a class="knopf">Ganze Meldung lesen</a><p class="klein">Stimme: KI von elevenlabs.io</p></div><button type="button" class="rund blatt nach" aria-label="Nächstes Video"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button>';
D.querySelector('.zu').onclick=()=>D.close();D.querySelector('.vor').onclick=()=>zeig(nr-1);D.querySelector('.nach').onclick=()=>zeig(nr+1);
D.onclick=e=>{if(e.target===D)D.close()};D.onkeydown=e=>{if(liste.length>1&&e.target.tagName!=='VIDEO'){if(e.key==='ArrowLeft')zeig(nr-1);if(e.key==='ArrowRight')zeig(nr+1)}};
D.onclose=()=>{D.querySelector('.leinwand').replaceChildren();document.documentElement.classList.remove('fest');her?.focus({preventScroll:true})};document.body.append(D)};
const kino=(a,l)=>{if(!D)bau();her=a;liste=l;document.documentElement.classList.add('fest');D.showModal();zeig(l.indexOf(a))};
$$('a[data-film]').forEach(a=>a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey)return;e.preventDefault();
 const f=a.closest('.film');
 if(!f||matchMedia('(min-width:761px)').matches){kino(a,f?[a]:$$('a[data-film]',a.closest('.regal')).filter(x=>x.offsetParent));return}
 const r=f.querySelector('.klapp'),i=r.firstElementChild;
 if(f.classList.toggle('offen')){const v=video(a);i.replaceChildren(v);los(v);zaehl(a.dataset.titel);setTimeout(()=>v.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}),320)}
 else{i.querySelector('video')?.pause();setTimeout(()=>f.classList.contains('offen')||i.replaceChildren(),320)}
 a.setAttribute('aria-expanded',f.classList.contains('offen'));a.querySelector('.was').textContent=f.classList.contains('offen')?'Video zuklappen':'Video zur Meldung'}));
// Regal blättern
$$('.regalz').forEach(z=>{const r=z.querySelector('.regal'),[l,n]=$$('.pfeile button',z);if(!l)return;const s=()=>{l.disabled=r.scrollLeft<8;n.disabled=r.scrollLeft+r.clientWidth>r.scrollWidth-8};l.onclick=()=>r.scrollBy({left:-r.clientWidth*.8,behavior:'smooth'});n.onclick=()=>r.scrollBy({left:r.clientWidth*.8,behavior:'smooth'});r.addEventListener('scroll',s,{passive:true});addEventListener('resize',s);s()});
// Filter nach Region
$$('.wahl').forEach(w=>{w.hidden=false;const ziel=document.getElementById(w.dataset.ziel),z=w.parentElement.querySelector('.anzahl');w.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;$$('button',w).forEach(x=>x.setAttribute('aria-pressed',x===b));const f=b.dataset.f;let n=0;$$('[data-region]',ziel).forEach(k=>{k.hidden=!(f==='alle'||f===k.dataset.region||f==='video'&&k.dataset.video);n+=!k.hidden});$$('.tagblock',ziel).forEach(t=>t.hidden=!t.querySelector('[data-region]:not([hidden])'));if(z)z.textContent=n+(ziel.classList.contains('regal')?' Video':' Meldung')+(n===1?'':ziel.classList.contains('regal')?'s':'en')})});
}
