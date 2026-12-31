const cfg=window.DEALS_CONFIG;let ALL=[],platform='All';
async function load(){
  let products=null;
  if(cfg.APPS_SCRIPT_URL){
    try{const r=await fetch(cfg.APPS_SCRIPT_URL+'?action=products');const j=await r.json();if(j.ok)products=j.products;}catch(e){}
  }
  if(!products){const r=await fetch('data/products-fallback.json');products=(await r.json()).products;}
  ALL=products.filter(p=>p.status!=='hidden');
  const cats=[...new Set(ALL.map(p=>p.category).filter(Boolean))].sort();
  document.getElementById('cat').innerHTML='<option value="">All categories</option>'+cats.map(c=>`<option>${c}</option>`).join('');
  // Admin se "Website" link ?q=CODE ke saath aata hai — wahi product khule.
  const qParam=new URLSearchParams(location.search).get('q');
  if(qParam)document.getElementById('q').value=qParam;
  render();schema();
}
function render(){
  const q=document.getElementById('q').value.trim().toLowerCase().replace('-','');
  const cat=document.getElementById('cat').value;
  const list=ALL.filter(p=>(platform==='All'||p.platform===platform)&&(!cat||p.category===cat)&&
    (!q||(p.code+p.name+p.brand+p.keywords).toLowerCase().replace('-','').includes(q)));
  document.getElementById('count').textContent=list.length+' deals showing';
  document.getElementById('grid').innerHTML=list.map(p=>`<article class="card">
    ${p.image?`<img src="${p.image}" alt="${p.name}" loading="lazy">`:''}
    <span class="badge">${p.platform}</span><span class="badge">${p.category||''}</span>
    <h3>${p.name}</h3><div class="muted">${p.brand||''}</div>
    <div>Product code: <span class="code">${p.code}</span></div>
    <a class="buy" href="${p.link}" target="_blank" rel="sponsored nofollow noopener">Check price on ${p.platform}</a>
    <div class="muted" style="margin-top:8px">#ad · Affiliate link — live price site par dekho.</div></article>`).join('')
    ||'<p class="muted">No deal found. Check the code — e.g. AMZ-001</p>';
}
function schema(){
  const s={"@context":"https://schema.org","@type":"ItemList","name":"Daily Deals Worldwide - My Budget Deal 99",
    "itemListElement":ALL.slice(0,50).map((p,i)=>({"@type":"ListItem","position":i+1,"item":{"@type":"Product","name":p.name,"sku":p.code,"brand":p.brand||undefined,"offers":{"@type":"Offer","url":p.link,"availability":"https://schema.org/InStock"}}}))};
  const el=document.createElement('script');el.type='application/ld+json';el.textContent=JSON.stringify(s);document.head.appendChild(el);
}
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{document.querySelectorAll('.chip').forEach(x=>x.classList.remove('on'));c.classList.add('on');platform=c.dataset.p;render();});
document.getElementById('q').oninput=render;document.getElementById('cat').onchange=render;
load();
