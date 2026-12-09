// Progressive enhancement for /articles/: the full list is static HTML; this only filters it.
(function(){
  var q=document.getElementById('lib-q'),count=document.getElementById('lib-count');
  if(!q)return;
  var items=[].slice.call(document.querySelectorAll('.lib-item')),groups=[].slice.call(document.querySelectorAll('.lib-group'));
  function run(){
    var terms=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean),shown=0;
    items.forEach(function(li){var ok=terms.every(function(t){return li.getAttribute('data-search').indexOf(t)>-1});li.hidden=!ok;if(ok)shown++;});
    groups.forEach(function(g){var list=g.querySelectorAll('.lib-item');if(!list.length)return;g.hidden=![].some.call(list,function(li){return !li.hidden});});
    count.textContent=terms.length?shown+' of '+items.length+' articles match':items.length+' articles';
  }
  q.addEventListener('input',run);run();
})();
