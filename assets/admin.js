const cfg=window.DEALS_CONFIG;
let PW=sessionStorage.getItem('admin_pw')||'',PRODUCTS=[],META={},PAGE=1;
const PER_PAGE=50;
const $=id=>document.getElementById(id);
const esc=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// added_on "2026-12-31 20:30 IST" ya purana "2026-12-31" — dono parse karo.
// Time na ho to sirf date dikhegi, jhootha time kabhi nahi banega.
function parseAdded(v){
  const m=String(v||'').match(/(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/);
  if(!m)return null;
  return {date:`${m[1]}-${m[2]}-${m[3]}`,time:m[4]?`${m[4]}:${m[5]}`:'',
          ts:Date.UTC(+m[1],+m[2]-1,+m[3],+(m[4]||0),+(m[5]||0))};
}
function fmtAdded(v){
  const p=parseAdded(v);
  if(!p)return '<span class="muted">date nahi hai</span>';
  const d=new Date(p.ts);
  const nice=d.toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
  return esc(nice)+(p.time?` · ${esc(p.time)} IST`:'');
}
function todayIST(){
  return new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Kolkata'}); // YYYY-MM-DD
}

async function api(payload){
  if(!cfg.APPS_SCRIPT_URL)throw new Error('Apps Script URL config me nahi hai. SETUP-HINGLISH.md follow karo.');
  const r=await fetch(cfg.APPS_SCRIPT_URL,{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify(payload)});
  return r.json();
}
async function tryLogin(pw){
  const j=await api({action:'verify',password:pw});
  if(!j.ok)throw new Error(j.error||'Password galat hai');
  PW=pw;sessionStorage.setItem('admin_pw',pw);
  $('loginBox').hidden=true;$('panel').hidden=false;
  loadList();
}
$('loginForm').onsubmit=async e=>{e.preventDefault();
  const m=$('loginMsg');m.textContent='Check ho raha hai…';
  try{await tryLogin($('pw').value);}catch(err){m.textContent=err.message;}};

async function loadList(){
  const r=await fetch(cfg.APPS_SCRIPT_URL+'?action=products');const j=await r.json();
  PRODUCTS=j.products||[];
  META={spreadsheet_id:j.spreadsheet_id||cfg.SPREADSHEET_ID||'',sheet_gid:(j.sheet_gid!==undefined?j.sheet_gid:0)};
  const cats=[...new Set(PRODUCTS.map(p=>p.category).filter(Boolean))].sort();
  const cur=$('fCategory').value;
  $('fCategory').innerHTML='<option value="">Sab category</option>'+cats.map(c=>`<option${c===cur?' selected':''}>${esc(c)}</option>`).join('');
  renderStats();renderList();
}

function renderStats(){
  const today=todayIST();
  const aaj=PRODUCTS.filter(p=>{const d=parseAdded(p.added_on);return d&&d.date===today;}).length;
  const byPlat={};PRODUCTS.forEach(p=>byPlat[p.platform]=(byPlat[p.platform]||0)+1);
  const missingLinks=PRODUCTS.filter(p=>!p.yt_link&&!p.ig_link).length;
  const card=(n,l)=>`<div class="stat"><b>${n}</b><span>${l}</span></div>`;
  $('stats').innerHTML=
    card(PRODUCTS.length,'Total products')+
    card(aaj,'Aaj live hue')+
    ['Amazon','Flipkart','Myntra','Ajio'].map(pl=>card(byPlat[pl]||0,pl)).join('')+
    card(missingLinks,'YT/IG link baki');
}

function filtered(){
  const q=$('q').value.trim().toLowerCase();
  const plat=$('fPlatform').value,cat=$('fCategory').value,st=$('fStatus').value;
  const from=$('fFrom').value,to=$('fTo').value;
  let list=PRODUCTS.filter(p=>{
    if(plat&&p.platform!==plat)return false;
    if(cat&&p.category!==cat)return false;
    if(st&&(p.status||'live')!==st)return false;
    if(from||to){
      const d=parseAdded(p.added_on);
      if(!d)return false;
      if(from&&d.date<from)return false;
      if(to&&d.date>to)return false;
    }
    if(q){
      const hay=[p.code,p.name,p.brand,p.category,p.platform,p.keywords,p.link,
                 p.yt_link,p.ig_link,p.x_link,p.pinterest_link,p.telegram_link]
                 .join(' ').toLowerCase();
      if(!hay.includes(q)&&!hay.replace(/-/g,'').includes(q.replace(/-/g,'')))return false;
    }
    return true;
  });
  const sort=$('fSort').value;
  const ts=p=>{const d=parseAdded(p.added_on);return d?d.ts:null;};
  list.sort((a,b)=>{
    if(sort==='name')return String(a.name).localeCompare(String(b.name));
    if(sort==='code')return String(a.code).localeCompare(String(b.code),undefined,{numeric:true});
    const ta=ts(a),tb=ts(b);
    if(ta===null&&tb===null)return String(a.code).localeCompare(String(b.code),undefined,{numeric:true});
    if(ta===null)return 1;  // bina date wale hamesha end me
    if(tb===null)return -1;
    return sort==='date_asc'?ta-tb:tb-ta;
  });
  return list;
}

function sheetLink(p){
  if(!META.spreadsheet_id||!p._row)return '';
  return `https://docs.google.com/spreadsheets/d/${META.spreadsheet_id}/edit#gid=${META.sheet_gid}&range=A${p._row}`;
}
function linkChips(p){
  const site=(cfg.SITE_URL||'../')+'?q='+encodeURIComponent(p.code);
  const items=[
    ['Affiliate',p.link],['Website',site],['YouTube',p.yt_link],['Instagram',p.ig_link],
    ['X',p.x_link],['Pinterest',p.pinterest_link],['Telegram',p.telegram_link],
    ['Sheet cell',sheetLink(p)]
  ].filter(([,u])=>u);
  return items.map(([l,u])=>`<a class="lchip" href="${esc(u)}" target="_blank" rel="noopener">${l}</a>`).join(' ');
}

function pagerHTML(pages){
  if(pages<=1)return '';
  let h=`<button class="small edit" ${PAGE<=1?'disabled':''} onclick="goPage(${PAGE-1})">← Peeche</button>`;
  for(let i=1;i<=pages;i++){
    if(i===1||i===pages||Math.abs(i-PAGE)<=2)
      h+=`<button class="small ${i===PAGE?'pgon':'edit'}" onclick="goPage(${i})">${i}</button>`;
    else if(Math.abs(i-PAGE)===3)h+='<span class="muted">…</span>';
  }
  h+=`<button class="small edit" ${PAGE>=pages?'disabled':''} onclick="goPage(${PAGE+1})">Aage →</button>`;
  return h;
}
window.goPage=n=>{PAGE=n;renderList();window.scrollTo({top:$('plist').offsetTop-80,behavior:'smooth'});};

function renderList(){
  const list=filtered();
  const pages=Math.max(1,Math.ceil(list.length/PER_PAGE));
  if(PAGE>pages)PAGE=pages;
  const start=(PAGE-1)*PER_PAGE,pageItems=list.slice(start,start+PER_PAGE);
  $('pcount').textContent=PRODUCTS.length;
  $('showing').textContent=list.length
    ?`${list.length} product mile — page ${PAGE}/${pages}, ${start+1}–${start+pageItems.length} dikh rahe hain (50 per page)`
    :'Koi product nahi mila. Search/filter badal kar dekho.';
  $('pagerTop').innerHTML=pagerHTML(pages);
  $('pagerBottom').innerHTML=pagerHTML(pages);
  $('plist').innerHTML=pageItems.map(p=>`<tr>
    <td class="code">${esc(p.code)}<br><button class="small edit" onclick="copyText('${esc(p.code)}',this)">Copy code</button></td>
    <td><b>${esc(p.name)}</b><br><span class="muted">${esc(p.brand||'')}${p.category?' · '+esc(p.category):''}${(p.status&&p.status!=='live')?' · <b>'+esc(p.status)+'</b>':''}</span></td>
    <td>${esc(p.platform)}</td>
    <td class="nowrap">${fmtAdded(p.added_on)}</td>
    <td class="links">${linkChips(p)}</td>
    <td class="nowrap"><button class="small edit" onclick="editP('${esc(p.code)}')">Edit</button>
    <button class="small del" onclick="delP('${esc(p.code)}')">Delete</button><br>
    <button class="small edit" onclick="copyText('${esc(p.link)}',this)">Copy link</button></td></tr>`).join('');
}
window.copyText=async(t,btn)=>{
  try{await navigator.clipboard.writeText(t);const o=btn.textContent;btn.textContent='Copy ho gaya ✓';setTimeout(()=>btn.textContent=o,1500);}
  catch(e){prompt('Copy karo:',t);}
};

['q','fPlatform','fCategory','fStatus','fSort','fFrom','fTo'].forEach(id=>{
  $(id).addEventListener('input',()=>{PAGE=1;renderList();});
  $(id).addEventListener('change',()=>{PAGE=1;renderList();});
});
$('clearFilters').onclick=()=>{
  ['q','fPlatform','fCategory','fStatus','fFrom','fTo'].forEach(id=>$(id).value='');
  $('fSort').value='date_desc';PAGE=1;renderList();
};

const FIELDS=['name','platform','link','brand','category','status','image','keywords',
              'yt_link','ig_link','x_link','pinterest_link','telegram_link'];
window.editP=code=>{const p=PRODUCTS.find(x=>x.code===code);if(!p)return;
  $('f_code').value=p.code;
  FIELDS.forEach(f=>$('f_'+f).value=p[f]||(f==='status'?'live':''));
  const d=parseAdded(p.added_on);
  $('f_added_on').value=d?(d.date+'T'+(d.time||'00:00')):'';
  $('formTitle').textContent='Edit karo: '+code;$('cancelEdit').hidden=false;window.scrollTo(0,0);};
window.delP=async code=>{if(!confirm(code+' delete kar dein?'))return;
  const j=await api({action:'delete',password:PW,code});alert(j.ok?'Delete ho gaya':j.error);loadList();};
function resetForm(){$('prodForm').reset();$('f_code').value='';
  $('formTitle').textContent='Naya product dalo';$('cancelEdit').hidden=true;}
$('cancelEdit').onclick=resetForm;
$('prodForm').onsubmit=async e=>{e.preventDefault();$('formMsg').textContent='Save ho raha hai…';
  const product={code:$('f_code').value};
  FIELDS.forEach(f=>product[f]=$('f_'+f).value.trim());
  // datetime-local "2026-12-31T20:30" -> "2026-12-31 20:30 IST". Khaali ho to
  // server abhi ka IST time lagayega (naya product) ya purana rakhega (edit).
  const dt=$('f_added_on').value;
  product.added_on=dt?dt.replace('T',' ')+' IST':'';
  try{const j=await api({action:product.code?'update':'add',password:PW,product});
    $('formMsg').textContent=j.ok?('Save ho gaya! Code: '+j.code+(j.added_on?' · Live: '+j.added_on:'')):j.error;
    if(j.ok){resetForm();loadList();}
  }catch(err){$('formMsg').textContent=err.message;}};

// Local test ke liye pure functions bahar rakhe hain (browser me koi asar nahi).
window.__adminTest={parseAdded,fmtAdded,filtered,PER_PAGE,
  setProducts:(p,m)=>{PRODUCTS=p;META=m||{};}};
if(PW)tryLogin(PW).catch(()=>sessionStorage.removeItem('admin_pw'));
