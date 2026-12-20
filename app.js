const KEY='expenses-web';
const load=()=>JSON.parse(localStorage.getItem(KEY)||'[]');
const save=x=>localStorage.setItem(KEY,JSON.stringify(x));
function render(){
  const items=load(), month=new Date().toISOString().slice(0,7);
  const cur=items.filter(i=>i.day.startsWith(month));
  const total=cur.reduce((s,i)=>s+i.amount,0);
  document.getElementById('total').textContent=total.toFixed(2)+' EGP';
  const by={}; cur.forEach(i=>by[i.category]=(by[i.category]||0)+i.amount);
  document.getElementById('report').innerHTML=Object.entries(by).sort((a,b)=>b[1]-a[1])
    .map(([c,v])=>`<p>${c}: ${v.toFixed(2)} EGP</p><div class="bar"><i style="width:${total?v/total*100:0}%"></i></div>`).join('')||'<p>لا مصاريف هذا الشهر بعد.</p>';
  document.getElementById('list').innerHTML=items.slice().reverse().slice(0,20)
    .map(i=>`<li><span>${i.day} · ${i.category} ${i.note?'· '+i.note:''}</span><b>${i.amount.toFixed(2)} EGP</b><button class="del" data-id="${i.id}">حذف</button></li>`).join('')||'<li>لا مصاريف بعد.</li>';
  document.querySelectorAll('.del').forEach(b=>b.onclick=()=>{save(load().filter(i=>i.id!=b.dataset.id));render()});
}
document.getElementById('add-form').onsubmit=e=>{
  e.preventDefault();
  const items=load();
  items.push({id:Date.now(),amount:+amount.value,category:category.value.trim(),note:note.value.trim(),day:new Date().toISOString().slice(0,10)});
  save(items); e.target.reset(); render();
};
render();
