const KEY='expenses-web';
const load=()=>JSON.parse(localStorage.getItem(KEY)||'[]');
const save=x=>localStorage.setItem(KEY,JSON.stringify(x));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const localDay=(d=new Date())=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
function render(){
  const items=load(), month=localDay().slice(0,7);
  const cur=items.filter(i=>i.day.startsWith(month));
  const total=cur.reduce((s,i)=>s+i.amount,0);
  document.getElementById('total').textContent=total.toFixed(2)+' EGP';
  const by={}; cur.forEach(i=>by[i.category]=(by[i.category]||0)+i.amount);
  document.getElementById('report').innerHTML=Object.entries(by).sort((a,b)=>b[1]-a[1])
    .map(([c,v])=>`<p>${esc(c)}: ${v.toFixed(2)} EGP</p><div class="bar"><i style="width:${total?v/total*100:0}%"></i></div>`).join('')||'<p>لا مصاريف هذا الشهر بعد.</p>';
  document.getElementById('list').innerHTML=items.slice().reverse().slice(0,20)
    .map(i=>`<li><span>${i.day} · ${esc(i.category)} ${i.note?'· '+esc(i.note):''}</span><b>${i.amount.toFixed(2)} EGP</b><button class="del" data-id="${i.id}">حذف</button></li>`).join('')||'<li>لا مصاريف بعد.</li>';
  document.querySelectorAll('.del').forEach(b=>b.onclick=()=>{save(load().filter(i=>i.id!=b.dataset.id));render()});
}
document.getElementById('add-form').onsubmit=e=>{
  e.preventDefault();
  const value=+amount.value, cat=category.value.trim();
  if(!Number.isFinite(value)||value<=0){alert('المبلغ لازم يكون أكبر من صفر');return}
  if(!cat){alert('اكتب التصنيف');return}
  const items=load();
  items.push({id:Date.now(),amount:value,category:cat,note:note.value.trim(),day:localDay()});
  save(items); e.target.reset(); render();
};
render();
