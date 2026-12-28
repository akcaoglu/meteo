"use strict";
loadSite().then(d=>{
 const all=d.archive||d.runs,open=new Set(d.runs.map(r=>r.id)),months=[...new Set(all.map(r=>r.issued_date.slice(0,7)))],select=$("month");
 for(const m of months){const o=el("option",when(m+"-15",{month:"long",year:"numeric"}));o.value=m;select.append(o)}
 const render=()=>{const rows=all.filter(r=>r.issued_date.startsWith(select.value)),list=clear("reports");$("count").textContent=rows.length+" rapor";
  for(const r of rows){const li=el("li"),links=el("div"),day=dayMonth(r.issued_date);if(open.has(r.id)){const a=link("Tahmini aç","./?rapor="+encodeURIComponent(r.id));a.setAttribute("aria-label","Tahmini aç, "+day);links.append(a)}
   const t=link("Rapor metni",REPO+r.report);t.setAttribute("aria-label","Rapor metni, "+day);links.append(t);li.append(el("strong",day+" "+weekday(r.issued_date)),el("span",tidy(r.summary),"quiet"),links);list.append(li)}};
 select.addEventListener("change",render);render();
}).catch(e=>{console.error(e);$("count").textContent="Raporlar yüklenemedi. ";$("count").append(link("GitHub’daki arşivi açın",REPO+"reports/README.md"))});
