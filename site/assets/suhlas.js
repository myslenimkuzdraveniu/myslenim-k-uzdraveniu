/* Súhlas s cookies (YouTube) + hudba 432 Hz + vložené videá.
   YouTube sa nenačíta, kým návštevník nesúhlasí (alebo sám neklikne na konkrétne video). */
(function(){
var K='mku-suhlas',KH='mku-hudba',V='VNiYeoLsQnA',ROK=365*864e5,BV=1,  /* BV = verzia lišty; pri zmene lišty zvýšiť, všetkých sa opýta znova */
    d=document,root=d.documentElement,c=null,st={};
try{c=JSON.parse(localStorage.getItem(K)||'null')}catch(e){}
if(c&&(c.v!==BV||!c.d||Date.now()-c.d>ROK))c=null;           /* rozhodnutie platí 12 mesiacov */
try{st=JSON.parse(localStorage.getItem(KH)||'{}')}catch(e){}
var ok=!!(c&&c.yt);

function rid(){return Math.random().toString(36).slice(2,10)+Date.now().toString(36)}
function setC(yt){c={v:BV,yt:yt,d:Date.now(),id:(c&&c.id)||rid()};try{localStorage.setItem(K,JSON.stringify(c))}catch(e){}ok=yt}

/* ---------- lišta ---------- */
var bar=null;
function privUrl(){return '/ochrana-osobnych-udajov/#cookies'}
function showBar(){
  if(!bar){
    bar=d.createElement('div');bar.className='cks';bar.setAttribute('role','dialog');bar.setAttribute('aria-labelledby','cksT');bar.setAttribute('aria-describedby','cksD');
    bar.innerHTML='<p class="ckst" id="cksT">Hudba, videá a cookies</p>'+
      '<p class="cksd" id="cksD">Hudba na pozadí a videá na tomto webe sa prehrávajú cez YouTube (Google Ireland Limited). Ak súhlasíš, YouTube sa načíta, hudba sa spustí a YouTube môže do tvojho zariadenia uložiť cookies a spracúvať tvoju IP adresu. Bez súhlasu web funguje bežne, len bez hudby a vložených videí. Voľbu môžeš kedykoľvek zmeniť v päte stránky cez „Nastavenia cookies“. <a href="'+privUrl()+'">Viac informácií</a></p>'+
      '<div class="cksb"><button type="button" class="ckb" data-v="0">Odmietnuť</button><button type="button" class="ckb" data-v="1">Súhlasím</button></div>';
    bar.addEventListener('click',function(e){var t=e.target.closest('.ckb');if(!t)return;decide(t.getAttribute('data-v')==='1')});
    d.body.appendChild(bar);
  }
  bar.hidden=false;root.classList.add('cksv');
}
function hideBar(){if(bar)bar.hidden=true;root.classList.remove('cksv')}
function decide(yes){
  var was=ok;setC(yes);hideBar();
  if(yes){embeds();if(st.on!==false)play();}
  else if(was){location.reload()}                    /* odvolanie súhlasu: odstráni prehrávače YouTube */
}

/* ---------- vložené videá ---------- */
function frame(el,auto){
  var id=el.getAttribute('data-yt'),f=d.createElement('iframe');
  f.src='https://www.youtube-nocookie.com/embed/'+id+(auto?'?autoplay=1':'');
  f.title=el.getAttribute('data-t')||'Video na YouTube';f.loading=auto?'eager':'lazy';
  f.setAttribute('allow','accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture');f.setAttribute('allowfullscreen','');
  el.innerHTML='';el.appendChild(f);el.classList.add('ytlon');
}
function embeds(){[].forEach.call(d.querySelectorAll('.ytl:not(.ytlon)'),function(el){frame(el,false)})}
d.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.ytlb');if(!b)return;frame(b.closest('.ytl'),true)});

/* ---------- hudba ---------- */
var b=d.querySelector('.hmb'),box=d.querySelector('.hmp'),p=null,ready=false,want=false,armed=false;
function save(on){try{var t=p&&ready&&p.getCurrentTime?p.getCurrentTime():(st.t||0);st={on:on,t:t};localStorage.setItem(KH,JSON.stringify(st))}catch(e){}}
function ui(on){if(!b)return;b.classList.toggle('hmon',on);b.setAttribute('aria-pressed',on?'true':'false');b.setAttribute('aria-label',(on?'Zastaviť':'Pustiť')+' hudbu: Prebúdzanie Ducha, 432 Hz, AncestorRA')}
function make(){
  if(p||!ok||!box)return;
  window.onYouTubeIframeAPIReady=function(){
    p=new YT.Player(box.appendChild(d.createElement('div')),{host:'https://www.youtube-nocookie.com',videoId:V,width:200,height:200,
      playerVars:{autoplay:0,controls:0,playsinline:1,start:Math.floor(st.t||0)},
      events:{onReady:function(){ready=true;p.setVolume(0);if(want){p.seekTo(st.t||0,true);p.playVideo()}},
              onStateChange:function(e){if(e.data===1){ui(true);disarm();fade()}else if(e.data===0){p.seekTo(0,true);p.playVideo()}else if(e.data===2&&want){ui(false)}}}});
  };
  var s=d.createElement('script');s.src='https://www.youtube.com/iframe_api';d.head.appendChild(s);
}
/* hudba potichu: hlasitosť 12 %, nábeh postupne počas 5 sekúnd */
var VOL=12,ft=null;
function fade(){if(!p||!p.setVolume||ft)return;var v=0;p.setVolume(0);ft=setInterval(function(){v+=1;p.setVolume(Math.min(v,VOL));if(v>=VOL){clearInterval(ft)}},5000/VOL)}
/* prehliadač niekedy zvuk bez ťuknutia nepustí – vtedy sa hudba rozbehne pri prvom ťuknutí kdekoľvek */
function g(e){if(e.target.closest&&(e.target.closest('.hmb')||e.target.closest('.cks')))return;if(want&&ready&&p.getPlayerState()!==1)p.playVideo()}
function arm(){if(armed)return;armed=true;['click','touchend','keydown'].forEach(function(t){d.addEventListener(t,g,true)})}
function disarm(){if(!armed)return;armed=false;['click','touchend','keydown'].forEach(function(t){d.removeEventListener(t,g,true)})}
function play(){if(!ok){showBar();return}want=true;make();if(ready)p.playVideo();arm();save(true)}
function stop(){want=false;disarm();ui(false);if(ready)p.pauseVideo();save(false)}
if(b){
  b.addEventListener('click',function(){b.classList.contains('hmon')?stop():play()});
  var ly=scrollY,acc=0;addEventListener('scroll',function(){var y=scrollY,dy=y-ly;ly=y;if(y<80){b.classList.remove('hmh');acc=0;return}acc=(acc>0)===(dy>0)?acc+dy:dy;if(acc>24)b.classList.add('hmh');else if(acc<-24)b.classList.remove('hmh')},{passive:true});
  addEventListener('pagehide',function(){if(want)save(true)});
  setInterval(function(){if(ready&&want)save(true)},5000);
}

/* ---------- päta: Nastavenia cookies ---------- */
d.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.cksl')){e.preventDefault();showBar()}});

/* ---------- štart ---------- */
function start(){
  if(!c){showBar();return}
  if(ok){embeds();if(st.on!==false)play()}
}
if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',start);else start();
})();

/* ---------- Zobraziť menej: vráti stránku späť na zatvorenú kartu ---------- */
document.addEventListener('toggle',function(e){
  var t=e.target;if(!t||!t.matches||!t.matches('details.more')||t.open)return;
  var c=t.closest('.card,.tq')||t.parentElement,hd=document.querySelector('.hds'),h=hd?hd.getBoundingClientRect().bottom:0,r=c.getBoundingClientRect();
  if(r.top<h+8){var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;window.scrollTo({top:window.scrollY+r.top-Math.max(h,0)-16,behavior:rm?'auto':'smooth'})}
},true);

/* ---------- Zdieľanie stránky v pätičke ---------- */
(function(){
  var d=document,b=d.querySelector('.fshb');if(!b)return;
  var url=b.getAttribute('data-url')||location.href,title=b.getAttribute('data-title')||d.title,ok=b.querySelector('.fshok'),n=b.querySelector('.fshn'),t;
  function say(m){if(!ok)return;ok.textContent=m;ok.classList.add('on');clearTimeout(t);t=setTimeout(function(){ok.classList.remove('on')},2200)}
  if(n&&navigator.share){n.hidden=false;n.addEventListener('click',function(){navigator.share({title:title,text:title,url:url}).catch(function(){})})}
  var c=b.querySelector('.fshc');
  if(c)c.addEventListener('click',function(){
    function fb(){var a=d.createElement('textarea');a.value=url;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';d.body.appendChild(a);a.select();try{d.execCommand('copy');say('Odkaz je skopírovaný')}catch(e){say(url)}d.body.removeChild(a)}
    if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(url).then(function(){say('Odkaz je skopírovaný')},fb);else fb();
  });
})();

/* ---------- Návrat z článku: myšlienky sa otvoria na karte článku ---------- */
(function(){
  var d=document,id=decodeURIComponent((location.hash||'').slice(1));
  if(!id)return;var c=d.getElementById(id);
  if(!c||!c.matches||!c.matches('a.mc'))return;
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  function go(){var hd=d.querySelector('.hds'),h=hd?Math.max(hd.getBoundingClientRect().bottom,0):0,r=c.getBoundingClientRect();window.scrollTo({top:window.scrollY+r.top-h-16,behavior:'auto'})}
  function bl(){if(d.activeElement===c)c.blur()}
  go();bl();window.addEventListener('load',function(){go();bl()});setTimeout(go,300);
})();
