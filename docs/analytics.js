"use strict";
function lineChart(root,rows,series,unit="°"){
 root.replaceChildren();
 const values=rows.flatMap(r=>series.map(s=>r[s.key])).filter(num);
 if(!values.length){root.append(el("p","Ölçüm veya tahmin verisi bekleniyor.","muted"));return}
 const w=Math.max(250,Math.min(620,root.clientWidth||620)),h=w<400?218:250,l=38,r=17,t=18,b=35,lo=Math.floor(Math.min(...values,0)),hi=Math.ceil(Math.max(...values,1)),x=i=>l+(w-l-r)*(rows.length===1?.5:i/(rows.length-1)),y=v=>t+(hi-v)/(hi-lo)*(h-t-b);
 const chart=svg("svg",{viewBox:"0 0 "+w+" "+h,class:"chart-svg",role:"img","aria-label":series.map(s=>s.label).join(", ")+"; "+rows.length+" tarih"});
 for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;chart.append(svg("line",{x1:l,x2:w-r,y1:y(v),y2:y(v),class:"axis"}),svg("text",{x:l-5,y:y(v)+4,"text-anchor":"end"},fmt(v)+unit))}
 const step=Math.max(1,Math.ceil(rows.length/(w<400?4:6)));
 rows.forEach((row,i)=>{if(i===rows.length-1||i%step===0&&rows.length-1-i>=step*.75)chart.append(svg("text",{x:x(i),y:h-12,"text-anchor":i===0?"start":i===rows.length-1?"end":"middle"},row.label||new Intl.DateTimeFormat("tr-TR",{day:"numeric",month:"short",timeZone:"UTC"}).format(new Date(row.date+"T12:00:00Z"))))});
 const legend=el("div",undefined,"chart-legend");
 series.forEach((s,j)=>{let prev=null;const color=s.color||["var(--cold)","var(--warm)","var(--model3)","var(--model4)","var(--model5)","var(--model6)"][j%6];rows.forEach((row,i)=>{const v=row[s.key];if(!num(v)){prev=null;return}if(prev&&(!row.breakBefore))chart.append(svg("line",{x1:x(prev.i),y1:y(prev.v),x2:x(i),y2:y(v),stroke:color,"stroke-width":2.8,"stroke-dasharray":["none","6 3","2 3","10 3 2 3","none","4 2"][j%6],"stroke-linecap":"round"}));const c=svg("circle",{cx:x(i),cy:y(v),r:rows.length<35?3.5:1.8,fill:color});c.append(svg("title",{},row.date+" · "+s.label+" "+fmt(v)+unit));chart.append(c);prev={i,v}});
 const label=el("span",s.label);const mark=el("i");mark.style.color=color;label.prepend(mark);legend.append(label)});
 const wrap=el("div",undefined,"chart-wrap");wrap.append(chart);root.append(legend,wrap);
 const details=el("details",undefined,"subdetails");details.append(el("summary","Grafik verileri"));table(details,["Tarih",...series.map(s=>s.label)],rows.map(row=>[row.date,...series.map(s=>num(row[s.key])?fmt(row[s.key])+unit:"—")]));root.append(details);
}
function renderWeek(r){lineChart($("week-chart"),r.days.map(d=>({...d,label:new Intl.DateTimeFormat("tr-TR",{day:"numeric",month:"short",timeZone:"UTC"}).format(new Date(d.date+"T12:00:00Z"))})),[{key:"tmin",label:"En düşük"},{key:"tmax",label:"En yüksek"}])}
let labData;
const paramNames={temp:"Sıcaklık",rhum:"Nem",dwpt:"Çiy noktası",wspd:"Rüzgâr",wpgt:"Hamle",wdir:"Yön",pres:"Basınç",prcp:"Yağış",snwd:"Kar",tsun:"Güneş",cldc:"Bulut",vsby:"Görüş"};
function initLab(d){
 labData=d;const net=d.network,root=clear("network-status");
 if(net){
  const on=net.stations.filter(s=>s.sample_count>0),off=net.stations.filter(s=>!s.sample_count),select=$("lab-station");
  for(const s of on)if(!Array.from(select.options).some(o=>o.value===s.id)){const o=el("option",s.name+" · "+s.id);o.value=s.id;select.append(o)}
  root.append(el("p",on.length+" istasyondan ölçüm alınıyor."));
  table(root,["İstasyon","Son ölçüm","Sıcaklık","Kabul edilen gün","Ölçülenler"],on.map(s=>[s.name,s.latest?new Date(s.latest.time).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul",dateStyle:"short",timeStyle:"short"}):"—",num(s.latest?.values?.temp)?fmt(s.latest.values.temp)+"°":"—",s.qc_days,s.parameters.map(f=>paramNames[f]||f).join(", ")||"—"]));
  if(off.length){const more=el("details",undefined,"subdetails");more.append(el("summary","Açık veri yayımlamayan "+off.length+" istasyon"),el("p",off.map(s=>s.name).join(", ")+".","muted"));root.append(more)}
  root.append(el("p","Son tarama "+new Date(net.checked_at).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul",dateStyle:"short",timeStyle:"short"})+". NOAA NCEI, Meteostat (CC BY 4.0) ve IEM. NOAA verileri yaklaşık beş gün gecikmelidir.","muted"));
 }else root.append(el("p","İlk ağ taraması bekleniyor.","muted"));
 for(const id of ["lab-lead","lab-field","lab-period","lab-station"])$(id).addEventListener("change",renderLab);
 $("archive-search").addEventListener("input",()=>document.querySelectorAll(".archive-row").forEach(a=>a.hidden=!a.dataset.date.includes($("archive-search").value.trim())));
}
function renderLab(){
 const d=labData,m=d.stations?.[scorePlace()]?.metrics||d.metrics,lead=Number($("lab-lead").value),field=$("lab-field").value,period=$("lab-period").value;
 const cutoff=period==="all"?"0000":new Date(Date.parse(d.asof+"T00:00:00Z")-Number(period)*86400000).toISOString().slice(0,10);
 const rows=m.daily.filter(r=>r.lead===lead&&r.date>=cutoff&&num(r[field])&&num(r[field+"_observed"])).sort((a,b)=>a.date.localeCompare(b.date)).map((r,i,a)=>({...r,error:r[field]-r[field+"_observed"],abs:Math.abs(r[field]-r[field+"_observed"]),breakBefore:i>0&&Date.parse(r.date)-Date.parse(a[i-1].date)>86400000}));
 const trend=$("lab-trend");trend.closest(".panel").classList.toggle("compact-panel",!rows.length);lineChart(trend,rows,[{key:field,label:"Tahmin",color:"var(--warm)"},{key:field+"_observed",label:"Ölçüm",color:"var(--cold)"}]);
 const months=clear("lab-months"),ext=clear("lab-extremes"),errors=clear("lab-errors");
 if(rows.length){errors.append(el("h3","Günlük mutlak tahmin hatası"));const chart=el("div");errors.append(chart);lineChart(chart,rows,[{key:"abs",label:"Mutlak hata",color:"var(--accent)"}]);const mean=a=>a.reduce((x,y)=>x+y,0)/a.length,stats=el("div",undefined,"lab-stat");for(const x of ["Ortalama hata: "+fmt(mean(rows.map(r=>r.abs)))+"°","Ortalama sapma: "+fmt(mean(rows.map(r=>r.error)))+"°","Eşleşme: "+rows.length])stats.append(el("span",x));trend.prepend(stats);
 const groups={};for(const r of rows)(groups[r.date.slice(0,7)]??=[]).push(r);months.append(el("h3","Aylık hata"));table(months,["Ay","Ortalama hata","Gün"],Object.entries(groups).map(([k,v])=>[k,fmt(mean(v.map(x=>x.abs)))+"°",v.length]));
 ext.append(el("h3","En büyük sapmalar"));table(ext,["Gün","Tahmin","Ölçüm","Fark"],[...rows].sort((a,b)=>b.abs-a.abs).slice(0,5).map(r=>[r.date,fmt(r[field]),fmt(r[field+"_observed"]),fmt(r.error)]));
 const csv=["date,lead,forecast,observed,error",...rows.map(r=>[r.date,r.lead,r[field],r[field+"_observed"],r.error].join(","))].join("\n");const btn=el("button","CSV indir","refresh-button");btn.type="button";btn.addEventListener("click",()=>{const a=document.createElement("a"),url=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));a.href=url;a.download="meteo-analiz.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});ext.append(btn)}
 const models=d.reference_network?.current_models||[],modelRoot=$("lab-models");if(models.length){const dates=[...new Set(models.flatMap(m=>m.days.map(x=>x.date)))].sort();lineChart(modelRoot,dates.map(date=>({date,...Object.fromEntries(models.map((m,i)=>["m"+i,m.days.find(v=>v.date===date)?.[field]??null]))})),models.map((m,i)=>({key:"m"+i,label:m.model})));modelRoot.append(el("p","Çankaya · "+(field==="tmin"?"en düşük":"en yüksek")+" sıcaklık, düzeltilmemiş model değerleri.","muted"))}else{modelRoot.replaceChildren(el("p","Bugünün model kayıtları henüz yok.","muted"))}
 const learning=clear("learning-status"),run=(d.stations?.[scorePlace()]?.runs||[])[0],w=run?.days.find(x=>x.lead===lead)?.weights?.[field],c=d.learning?.cells?.[scorePlace()+"|"+lead+"|"+field];
 learning.append(el("p","Her modelin bu istasyondaki son 60 günlük ve geçen yılın aynı dönemindeki hatası ölçülür. Sapması çıkarılır, daha tutarlı modele daha çok ağırlık verilir. Son bir yılın sınamasında eski yöntemi geçemezse düzeltme kapanır."));
 if(w&&Object.keys(w).length)table(learning,["Model","Çıkarılan sapma","Ağırlık"],Object.entries(w).sort((a,b)=>b[1].weight-a[1].weight).map(([n,x])=>[n,(x.bias>0?"+":"")+fmt(x.bias)+"°",pct(x.weight)]));
 if(c)learning.append(el("p",(data.stations?.[scorePlace()]?.name||"")+", "+lead+" gün önce: "+(c.status==="active"?"düzeltme açık":c.status==="baseline"?"düzeltme kapalı":"veri birikiyor")+", "+c.n+" günle sınandı.","muted"));
 const station=$("lab-station").value,obs=(d.reference_network?.observations||[]).filter(o=>o.station===station&&o.date>=cutoff).sort((a,b)=>a.date.localeCompare(b.date)).map((o,i,a)=>({...o,tmin:o.temp_qc?o.tmin:null,tmax:o.temp_qc?o.tmax:null,breakBefore:i>0&&Date.parse(o.date)-Date.parse(a[i-1].date)>86400000}));lineChart($("lab-observations"),obs,[{key:"tmin",label:"Ölçülen en düşük"},{key:"tmax",label:"Ölçülen en yüksek"}]);
}
