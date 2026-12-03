(function(){
var d=document;
var rok=d.getElementById('rok');if(rok)rok.textContent=new Date().getFullYear();
// menu mobilne
var bg=d.getElementById('burger'),mn=d.getElementById('menu');
bg.addEventListener('click',function(){var o=mn.classList.toggle('on');bg.setAttribute('aria-expanded',o);d.body.style.overflow=o?'hidden':''});
// pasek akcji na telefonie po minieciu pierwszego ekranu
var mob=d.getElementById('mob'),zn=d.querySelector('.hero .btn,.ph .btn,.ph-plain h1,.det h1');
if(mob&&zn)new IntersectionObserver(function(en){mob.classList.toggle('widac',!en[0].isIntersecting&&en[0].boundingClientRect.top<0)}).observe(zn);
// powiekszenie zdjec
var df=d.querySelector('.det-foto[onclick]');
var lb=d.getElementById('lb');
if(lb){
 var li=lb.querySelector('img'),lp=lb.querySelector('p'),zest=[],ix=0;
 var pokaz=function(){var z=zest[ix];li.src=z[0];li.alt=z[1];lp.textContent=z[1]+(zest.length>1?'  ('+(ix+1)+'/'+zest.length+')':'');lb.querySelector('.l').style.display=lb.querySelector('.r').style.display=zest.length>1?'':'none'};
 var otworz=function(z,i){zest=z;ix=i;pokaz();lb.classList.add('on');lb.querySelector('.x').focus()};
 var zamknij=function(){lb.classList.remove('on');li.removeAttribute('src')};
 lb.querySelector('.x').onclick=zamknij;
 lb.querySelector('.l').onclick=function(){ix=(ix-1+zest.length)%zest.length;pokaz()};
 lb.querySelector('.r').onclick=function(){ix=(ix+1)%zest.length;pokaz()};
 lb.addEventListener('click',function(e){if(e.target===lb)zamknij()});
 d.addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='Escape')zamknij();if(e.key==='ArrowLeft')lb.querySelector('.l').click();if(e.key==='ArrowRight')lb.querySelector('.r').click()});
 var sx=0;lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});
 lb.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>50)lb.querySelector(dx<0?'.r':'.l').click()});
 var el=[].slice.call(d.querySelectorAll('[data-duze]'));
 var zb=el.map(function(x){return[x.dataset.duze,x.dataset.opis||'']});
 el.forEach(function(x,i){x.addEventListener('click',function(){otworz(zb,i)})});
}
// pasy kart ze strzalkami i przeciaganiem mysza
d.querySelectorAll('.strz').forEach(function(s){
 var p=d.getElementById(s.dataset.pas),w=s.querySelector('.w'),n=s.querySelector('.n');
 function krok(){var k=p.querySelector('.karta');return k.getBoundingClientRect().width+24}
 function stan(){w.disabled=p.scrollLeft<4;n.disabled=p.scrollLeft+p.clientWidth>=p.scrollWidth-4}
 w.onclick=function(){p.scrollBy({left:-krok(),behavior:'smooth'})};
 n.onclick=function(){p.scrollBy({left:krok(),behavior:'smooth'})};
 p.addEventListener('scroll',stan,{passive:true});window.addEventListener('resize',stan);stan();
 var dn=false,x0=0,s0=0,ruch=0;
 p.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse')return;dn=true;ruch=0;x0=e.clientX;s0=p.scrollLeft;p.style.scrollSnapType='none'});
 window.addEventListener('pointermove',function(e){if(!dn)return;var dx=e.clientX-x0;ruch=Math.max(ruch,Math.abs(dx));p.scrollLeft=s0-dx});
 window.addEventListener('pointerup',function(){if(!dn)return;dn=false;p.style.scrollSnapType=''});
 p.addEventListener('click',function(e){if(ruch>6){e.stopPropagation();e.preventDefault()}},true);
 p.addEventListener('dragstart',function(e){e.preventDefault()});
});
// formularz (podglad)
var f=d.getElementById('form');
if(f)f.addEventListener('submit',function(e){e.preventDefault();d.getElementById('info').textContent='To podgląd strony: po uruchomieniu na ecotekhome.pl zapytania z formularza będą trafiać na biuro@ecotekhome.eu.'});
// mapa: od razu statyczna z pinezka, Google po kliknieciu lub po zgodzie
var mp=d.getElementById('mapa');
if(mp){
 var mapa=function(){if(mp.dataset.ok)return;mp.dataset.ok=1;mp.innerHTML='<iframe title="Mapa dojazdu: EcoTek Home, ul. Mała 5, Gorzów Wielkopolski" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d1208!2d15.2176403!3d52.7276919!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x47071f5808f9c43b%3A0xfcecc2bc525fbc9f!2sEcoTek%20Home%20Sp.%20z%20o.o.!5e0!3m2!1spl!2spl!4v1796284880000!5m2!1spl!2spl" allowfullscreen></iframe>'};
 d.getElementById('mapa-btn').onclick=mapa;
 var zg='';try{zg=localStorage.getItem('ecotek_zgoda')}catch(e){}
 if(zg==='tak')new IntersectionObserver(function(en,o){if(en[0].isIntersecting){mapa();o.disconnect()}},{rootMargin:'200px'}).observe(mp);
}
// cookies
var ck=d.getElementById('cook');
if(ck)ck.querySelectorAll('button').forEach(function(b){b.onclick=function(){try{localStorage.setItem('ecotek_zgoda',b.dataset.z)}catch(e){}ck.hidden=true}});
})();
