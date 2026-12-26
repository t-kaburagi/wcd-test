(function(){
  var r=document.documentElement;
  function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
  function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
  var fs=document.getElementById('fs'),th=document.getElementById('th');
  function applyFs(big){r.style.setProperty('--fs',big?'20px':'17px');fs.setAttribute('aria-pressed',big);fs.textContent=big?'文字 標準':'文字 大'}
  function applyTh(d){r.dataset.theme=d?'dark':'light';th.setAttribute('aria-pressed',d);th.textContent=d?'明色':'暗色'}
  applyFs(get('fs')==='1');
  applyTh(get('th')?get('th')==='d':matchMedia('(prefers-color-scheme: dark)').matches);
  fs.onclick=function(){var b=fs.getAttribute('aria-pressed')!=='true';applyFs(b);set('fs',b?'1':'0')};
  th.onclick=function(){var d=th.getAttribute('aria-pressed')!=='true';applyTh(d);set('th',d?'d':'l')};

  var menu=document.getElementById('menu'),nav=document.getElementById('nav');
  menu.onclick=function(){var o=nav.classList.toggle('open');menu.setAttribute('aria-expanded',o)};
  nav.onclick=function(e){if(e.target.tagName==='A'){nav.classList.remove('open');menu.setAttribute('aria-expanded',false)}};

  // テスト版のみ:イラスト案の切り替え(?art=b で案2を最初に表示)
  var arts=document.querySelectorAll('[data-art]');
  function showArt(k){
    arts.forEach(function(b){
      var on=b.dataset.art===k;b.setAttribute('aria-pressed',on);
      document.getElementById('art-'+b.dataset.art).toggleAttribute('hidden',!on);
    });
  }
  arts.forEach(function(b){b.onclick=function(){showArt(b.dataset.art)}});
  if(arts.length&&new URLSearchParams(location.search).get('art')==='b')showArt('b');

  // 終了した研究発表会を隠す(サイトは更新時にしか作り直されないため)。日本時間で判定し、最終日の当日は表示する
  var cards=document.querySelectorAll('.upcoming');
  if(cards.length){
    var today=Number(new Date(Date.now()+9*3600*1000).toISOString().slice(0,10).replace(/-/g,''));
    var shown=0;
    cards.forEach(function(c){if(Number(c.dataset.end)<today)c.hidden=true;else shown++});
    document.getElementById('no-event').hidden=shown>0;
  }
})();
