const cfg=window.DEALS_CONFIG;let PW=sessionStorage.getItem('admin_pw')||'',PRODUCTS=[];
async function api(payload){
  if(!cfg.APPS_SCRIPT_URL)throw new Error('Apps Script URL config me nahi hai. SETUP-HINGLISH.md follow karo.');
  const r=await fetch(cfg.APPS_SCRIPT_URL,{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify(payload)});
  return r.json();
}
async function tryLogin(pw){
  const j=await api({action:'verify',password:pw});
  if(!j.ok)throw new Error(j.error||'Password galat hai');
  PW=pw;sessionStorage.setItem('admin_pw',pw);
  document.getElementById('loginBox').hidden=true;document.getElementById('panel').hidden=false;
  loadList();
}
document.getElementById('loginForm').onsubmit=async e=>{e.preventDefault();
  const m=document.getElementById('loginMsg');m.textContent='Check ho raha hai…';
  try{await tryLogin(document.getElementById('pw').value);}catch(err){m.textContent=err.message;}};
async function loadList(){
  const r=await fetch(cfg.APPS_SCRIPT_URL+'?action=products');const j=await r.json();
  PRODUCTS=j.products||[];
  document.getElementById('pcount').textContent=PRODUCTS.length;
  document.getElementById('plist').innerHTML=PRODUCTS.map(p=>`<tr><td class="code">${p.code}</td><td>${p.name}</td><td>${p.platform}</td>
   <td><button class="small edit" onclick="editP('${p.code}')">Edit</button>
   <button class="small del" onclick="delP('${p.code}')">Delete</button></td></tr>`).join('');
}
window.editP=code=>{const p=PRODUCTS.find(x=>x.code===code);if(!p)return;
  f_code.value=p.code;f_name.value=p.name;f_platform.value=p.platform;f_link.value=p.link;
  f_brand.value=p.brand||'';f_category.value=p.category||'';f_image.value=p.image||'';f_keywords.value=p.keywords||'';
  formTitle.textContent='Edit karo: '+code;cancelEdit.hidden=false;window.scrollTo(0,0);};
window.delP=async code=>{if(!confirm(code+' delete kar dein?'))return;
  const j=await api({action:'delete',password:PW,code});alert(j.ok?'Delete ho gaya':j.error);loadList();};
cancelEdit.onclick=()=>{prodForm.reset();f_code.value='';formTitle.textContent='Naya product dalo';cancelEdit.hidden=true;};
prodForm.onsubmit=async e=>{e.preventDefault();formMsg.textContent='Save ho raha hai…';
  const product={code:f_code.value,name:f_name.value,platform:f_platform.value,link:f_link.value,
    brand:f_brand.value,category:f_category.value,image:f_image.value,keywords:f_keywords.value};
  try{const j=await api({action:f_code.value?'update':'add',password:PW,product});
    formMsg.textContent=j.ok?('Save ho gaya! Code: '+j.code):j.error;
    if(j.ok){prodForm.reset();f_code.value='';formTitle.textContent='Naya product dalo';cancelEdit.hidden=true;loadList();}
  }catch(err){formMsg.textContent=err.message;}};
if(PW)tryLogin(PW).catch(()=>sessionStorage.removeItem('admin_pw'));
