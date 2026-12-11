(function(){
  var h=document.querySelector('[data-header]'),btn=document.querySelector('[data-menu]'),m=document.getElementById('mnav');
  function onScroll(){if(h)h.classList.toggle('solid',window.scrollY>40)}
  onScroll();window.addEventListener('scroll',onScroll,{passive:true});
  if(btn&&m)btn.addEventListener('click',function(){var o=m.hidden;m.hidden=!o;h.classList.toggle('open',o);btn.setAttribute('aria-expanded',String(o));document.body.style.overflow=o?'hidden':''});
  // lightbox
  var lb=document.querySelector('[data-lb]');
  if(lb){var img=lb.querySelector('img'),list=[],i=0;
    function show(n){i=(n+list.length)%list.length;img.src=list[i].href;img.alt=(list[i].querySelector('img')||{}).alt||'';}
    document.querySelectorAll('[data-gallery]').forEach(function(g){
      var items=[].slice.call(g.querySelectorAll('[data-lbi]'));
      items.forEach(function(a,k){a.addEventListener('click',function(e){e.preventDefault();list=items;show(k);lb.hidden=false;document.body.style.overflow='hidden'})})});
    function close(){lb.hidden=true;img.removeAttribute('src');document.body.style.overflow=''}
    lb.querySelector('.lb-x').onclick=close;lb.querySelector('.lb-p').onclick=function(){show(i-1)};lb.querySelector('.lb-n').onclick=function(){show(i+1)};
    lb.addEventListener('click',function(e){if(e.target===lb)close()});
    document.addEventListener('keydown',function(e){if(lb.hidden)return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1)});
  }
  // youtube facade
  document.querySelectorAll('[data-yt]').forEach(function(b){b.addEventListener('click',function(){
    var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.yt+'?autoplay=1&start='+(b.dataset.start||0);
    f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.title='The Brickyard on Main video';b.innerHTML='';b.appendChild(f);},{once:true})});
  // hide fallback note once HoneyBook renders
  var hb=document.querySelector('.hb-wrap');
  if(hb&&'MutationObserver' in window){var mo=new MutationObserver(function(){if(hb.querySelector('iframe')){var f=hb.querySelector('.hb-fallback');if(f)f.style.opacity='.7';mo.disconnect()}});mo.observe(hb,{childList:true,subtree:true})}
})();
