"use strict";
let site,station="17130",field="tmin";
const PARAM={temp:"sıcaklık",rhum:"nem",dwpt:"çiy noktası",wspd:"rüzgâr",wpgt:"hamle",wdir:"yön",pres:"basınç",prcp:"yağış",snwd:"kar",tsun:"güneş",cldc:"bulut",vsby:"görüş"};
const cell=k=>site.learning?.cells?.[`${station}|${k}|${field}`],shown=c=>c.status==="active"?c.mae:c.median_mae;
const fieldName=()=>field==="tmin"?"en düşük":"en yüksek";
function update(){
 choices("places",PLACE_LIST.filter(([k])=>k!=="cankaya"),station,v=>{station=v;saved("meteo-station",v);update()});
 choices("fields",[["tmin","En düşük"],["tmax","En yüksek"]],field,v=>{field=v;update()});
 const cells=[1,2,3,4,5,6,7].map(cell).filter(c=>c&&num(c.mae)&&num(c.median_mae)),one=cells.find(c=>c.lead===1);
 if(one){const gain=Math.round(100*(1-shown(one)/one.median_mae));$("claim").textContent=`Yarının ${fieldName()} sıcaklığında ortalama ${fmt(shown(one))} °C yanılıyoruz.`+(gain>=2?` Bu, eski yöntemden yüzde ${gain} daha az.`:"")}
 else $("claim").textContent="Bu istasyon için sınama sonucu henüz yok.";
 lineChart($("error-chart"),cells.map(c=>({label:c.lead+" gün",now:shown(c),old:c.median_mae,same:c.persistence_mae})),[{key:"now",label:"METEO",color:"var(--stone)",strong:true},{key:"old",label:"Eski yöntem",color:"var(--frost-ink)"},{key:"same",label:"Bilinen son gün sürseydi",color:"var(--c3)"}]);
 $("method-note").textContent=one?`${PLACES[station]} istasyonunda ${when(one.first,{month:"long",year:"numeric"})} ile ${when(one.last,{month:"long",year:"numeric"})} arasındaki ${one.n} gün, yalnız o tarihte bilinebilecek verilerle yeniden tahmin edildi. Eski yöntem, üç modelin düzeltilmemiş ortancasıdır.${station==="17130"?" Bu istasyon Çankaya noktasına yaklaşık 6 km uzaktadır; Çankaya’da kamuya açık ölçüm yoktur.":""}`:"";
 trend();rainScores();learning();contests();trials();liveTable();models();history();
}
const daily=()=>site.stations?.[station]?.metrics?.daily||[];
const since=()=>{const p=$("period").value;return p==="all"?"0":new Date(Date.parse(site.asof+"T00:00:00Z")-Number(p)*864e5).toISOString().slice(0,10)};
const gaps=a=>a.map((r,i)=>({...r,gap:i>0&&Date.parse(r.date)-Date.parse(a[i-1].date)>864e5}));
function trend(){
 const lead=Number($("lead").value),rows=gaps(daily().filter(r=>r.lead===lead&&r.date>=since()&&num(r[field])&&num(r[field+"_observed"])).sort((a,b)=>a.date.localeCompare(b.date))),root=$("trend");
 lineChart(root,rows,[{key:field,label:"Tahmin",color:"var(--stone)",strong:true},{key:field+"_observed",label:"Ölçüm",color:"var(--frost-ink)"}],{empty:"Bu seçim için ölçümle eşleşen tahmin henüz yok.",zero:false});
 if(!rows.length)return;
 const e=rows.map(r=>r[field]-r[field+"_observed"]),mean=a=>a.reduce((x,y)=>x+y,0)/a.length,b=mean(e);
 root.prepend(el("p",`${rows.length} günde ortalama hata ${fmt(mean(e.map(Math.abs)))} °C. Tahminler ölçümden ortalama ${fmt(Math.abs(b))} °C ${b<0?"düşük":"yüksek"} kaldı.`));
 const temp=rows.filter(r=>r.provisional).length;if(temp)root.firstChild.append(` Son ölçümlerin ${temp} günü geçicidir; saatlik kayıt gelince yenilenir.`);
 root.firstChild.style.marginBottom="1rem";
 const btn=el("button","Verileri CSV olarak indir","button");btn.type="button";btn.style.marginTop="1rem";
 btn.addEventListener("click",()=>{const csv=["date,lead,forecast,observed",...rows.map(r=>[r.date,r.lead,r[field],r[field+"_observed"]].join(","))].join("\n"),a=el("a"),u=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));a.href=u;a.download=`meteo-${station}-${field}-${lead}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});root.append(btn);
}
function rainScores(){
 const root=clear("rain"),rows=(site.stations?.[station]?.metrics?.all||[]).filter(r=>r.rain.n),seen=daily().filter(r=>num(r.rain_observed));
 root.append(el("p","İstasyonda ölçülen yağış, bir gün önce saat 21.00’den o gün 21.00’e kadarki toplamdır. En az 1 mm yağan gün yağışlı sayılır.","measure"));
 const last=seen.sort((a,b)=>b.date.localeCompare(a.date))[0];if(last)root.append(el("p",`Son ölçüm: ${dayMonth(last.date)}, ${fmt(last.rain_observed)} mm.`));
 if(!rows.length){root.append(el("p","Olasılıklı yağış tahminleri 28 Aralık 2026’da başladı. İlk günler ölçülünce sonuçlar burada görünür.","quiet measure"));return}
 table(root,["Kaç gün önce","Olasılık hatası","Bilinen yağış","Boş alarm","Kaçırılan","Gün sayısı"],rows.map(r=>[r.lead,fmt(r.rain.brier,2),r.rain.hits,r.rain.false_alarms,r.rain.misses,r.rain.n]),[1,2,3,4,5]);
 root.append(el("p","Olasılık hatası Brier skorudur: 0 kusursuzdur, her gün yüzde 50 demek 0,25 verir. Az sayıda günle sonuç çıkarılmaz.","quiet small measure"));
}
function trials(){
 const root=clear("trials"),c=site.candidates,list=(c?.rows||[]).filter(r=>r.station===station);
 root.append(el("p","Bu kaynaklar her gün kaydedilir ve aynı günlerde bizim tahminimizle karşılaştırılır. Tahmine karışmazlar.","measure"));
 if(!list.length){root.append(el("p","Karşılaştırma henüz başlamadı.","quiet"));return}
 table(root,["Kaynak","Konu","Gün","Bize göre hata","Durum"],list.map(r=>[r.source,r.kind==="rain"?"Yağış olasılığı":"Sıcaklık",r.days,num(r.gain)&&r.enough?(r.gain>0?"%"+fmt(100*r.gain)+" az":"%"+fmt(-100*r.gain)+" çok"):"—",r.enough?"Karşılaştırılabilir":"Veri birikiyor"]),[2]);
 root.append(el("p",`Sonuç için en az ${c.min_days} gün, yağışta ayrıca en az ${c.min_rain_days} yağışlı gün gerekir.`,"quiet small measure"));
}
const recipe=c=>c?`son ${c.window} gün, geçen yılın aynı dönemi ±${c.season} gün, ${c.power>=2?"güçlü":"ılımlı"} ağırlık farkı`:"";
const FROST={ensemble:"topluluk üyelerinin payı",errors:"istasyondaki geçmiş hatalar",blend:"istasyondaki geçmiş hatalar ile altı modelin payının ortalaması"};
const WHY={better:"yeni yöntem kazandı","gain too small":"fark çok küçüktü, değişmedi","could be luck":"fark şans olabilirdi, değişmedi","current is best":"yürürlükteki en iyisiydi","too few days":"yeterli gün yoktu","too few frost days":"yeterli don günü yoktu"};
function learning(){
 const root=clear("learning"),d=site.stations?.[station]?.runs?.[0]?.days.find(x=>x.lead===1),w=d?.weights?.[field],m=site.learning?.methods?.[station];
 root.append(el("p","Her gün her modelin bu istasyondaki hatası yeniden ölçülür. Modelin alışılmış sapması çıkarılır, daha tutarlı olan modele daha çok ağırlık verilir. Düzeltme, son bir yılın sınamasında eski yöntemi geçemezse kendiliğinden kapanır.","measure"));
 if(m)root.append(el("p",`Yürürlükteki ayar: ${recipe(m.temperature)}. Don olasılığı: ${FROST[m.frost]}.`,"measure"));
 if(w&&Object.keys(w).length){root.append(el("h3",`Yarının ${fieldName()} sıcaklığı için bugünkü ağırlıklar`));table(root,["Model","Çıkarılan sapma","Ağırlık"],Object.entries(w).sort((a,b)=>b[1].weight-a[1].weight).map(([n,x])=>[n,(x.bias>0?"+":"")+deg(x.bias),pct(x.weight)]),[1,2])}
}
function contests(){
 const root=clear("contests"),list=site.learning?.contests||[];
 root.append(el("p","Her ay 16 sıcaklık ayarı ve üç don hesabı geçmiş veride yarışır. Sıcaklıkta aday eski günlerle seçilir, seçimde kullanılmayan son 180 günde yürürlükteki yöntemle karşılaştırılır. Don hesapları son bir yılda karşılaştırılır. Fark küçükse veya şansla açıklanabiliyorsa hiçbir şey değişmez.","measure"));
 if(!list.length){root.append(el("p","İlk yarışma henüz yapılmadı.","quiet"));return}
 table(root,["Tarih","Konu","Sonuç","Hatadaki azalma","Gün"],list.flatMap(c=>{const r=c.stations[station];return r?[["Sıcaklık",r.temperature],["Don olasılığı",r.frost]].map(([n,x])=>[when(c.date,{day:"numeric",month:"long",year:"numeric"}),n,WHY[x.reason]||x.reason,num(x.gain)?"%"+fmt(100*x.gain):"—",x.days??"—"]):[]}),[3,4]);
}
function liveTable(){
 const root=clear("live-table"),rows=(site.stations?.[station]?.metrics?.all||[]).filter(r=>r.tmin.n||r.tmax.n);
 if(!rows.length){root.append(el("p","Yayımlanan tahminler ölçümle eşleştikçe burada görünür.","quiet"));return}
 table(root,["Kaç gün önce","En düşükte hata","Sapma","En yüksekte hata","Sapma","Gün sayısı"],rows.map(r=>[r.lead,deg(r.tmin.mae),deg(r.tmin.bias),deg(r.tmax.mae),deg(r.tmax.bias),r.tmin.n]),[1,2,3,4,5]);
 root.append(el("p","Hata, tahminle ölçüm arasındaki farkın ortalama büyüklüğüdür. Sapma eksiyse tahminler ölçümden soğuk kalmıştır.","quiet small measure"));
}
function models(){
 const root=clear("models"),m=site.reference_network?.current_models||[];if(!m.length){root.append(el("p","Bugünün model kayıtları henüz yok.","quiet"));return}
 const dates=[...new Set(m.flatMap(x=>x.days.map(d=>d.date)))].sort();root.append(el("p",`Çankaya için ${fieldName()} sıcaklık, düzeltilmemiş değerler.`));
 table(root,["Model",...dates.map(shortDate)],m.map(x=>[x.model,...dates.map(d=>deg(x.days.find(v=>v.date===d)?.[field]))]),dates.map((_,i)=>i+1));
}
function modelScores(){
 const root=clear("model-scores"),s=site.reference_network?.scores||[];root.append(el("p","Canlı arşivdeki düzeltilmemiş model tahminlerinin ortalama hatası.","measure"));
 if(!s.length){root.append(el("p","Eşleşen ölçüm henüz yok.","quiet"));return}
 table(root,["İstasyon","Kaç gün önce","Sıcaklık","Model","Hata","Gün sayısı"],s.map(x=>[PLACES[x.station]||x.station,x.lead,x.field==="tmin"?"En düşük":"En yüksek",x.model,deg(x.mae),x.n]),[1,4,5]);
}
function history(){
 const select=$("target-date"),dates=[...new Set(daily().map(r=>r.date))].sort().reverse(),old=select.value;
 select.replaceChildren(...dates.map(d=>{const o=el("option",dayMonth(d));o.value=d;return o}));if(dates.includes(old))select.value=old;select.disabled=!dates.length;
 const root=clear("history"),rows=daily().filter(r=>r.date===select.value).sort((a,b)=>b.lead-a.lead);
 if(!rows.length){root.append(el("p","Ölçümle eşleşen gün henüz yok.","quiet"));return}
 root.append(el("p",`Ölçülen en düşük ${deg(rows[0].tmin_observed)}, en yüksek ${deg(rows[0].tmax_observed)}${num(rows[0].rain_observed)?`, yağış ${fmt(rows[0].rain_observed)} mm`:""}.${rows[0].provisional?" Sıcaklıklar geçicidir.":""}`));
 table(root,["Tahmin tarihi","Kaç gün önce","En düşük","En yüksek"],rows.map(r=>[dayMonth(r.issue),r.lead,deg(r.tmin),deg(r.tmax)]),[1,2,3]);
}
function observations(){
 const id=$("station").value,rows=gaps((site.reference_network?.observations||[]).filter(o=>o.station===id&&o.temp_qc).sort((a,b)=>a.date.localeCompare(b.date)));
 lineChart($("observations"),rows,[{key:"tmin",label:"En düşük",color:"var(--frost-ink)"},{key:"tmax",label:"En yüksek",color:"var(--steppe-ink)"}],{zero:false,empty:"Bu istasyonda kabul edilen tam gün henüz yok."});
}
function network(){
 const root=clear("network"),n=site.network,s=$("station"),known=n?.stations.filter(x=>x.sample_count>0)||[];
 for(const [v,t] of [["17130","Ankara Bölge"],["LTAC","Esenboğa"],...known.filter(x=>!["17130","LTAC"].includes(x.id)).map(x=>[x.id,x.name])]){const o=el("option",t);o.value=v;s.append(o)}
 if(n){const off=n.stations.length-known.length;root.append(el("p",`${known.length} istasyondan ölçüm alınıyor. Taranan ${off} istasyon açık veri yayımlamıyor.`));
 table(root,["İstasyon","Son ölçüm","Sıcaklık","Kabul edilen gün","Ölçülenler"],known.map(x=>[x.name,x.latest?localTime(x.latest.time,{dateStyle:"short",timeStyle:"short"}):"—",deg(x.latest?.values?.temp),x.qc_days,x.parameters.map(f=>PARAM[f]||f).join(", ")]),[2,3])}
 const st=site.reference_network?.status;if(st){const bad=st.sources.filter(x=>x.status==="failed"||x.status==="empty");root.append(el("p",`Son veri taraması ${localTime(st.checked_at,{day:"numeric",month:"long",hour:"2-digit",minute:"2-digit"})}. `+(bad.length?"Alınamayan kaynaklar: "+bad.map(x=>x.source).join(", ")+".":"Tüm model ve havalimanı kaynakları alındı.")))}
 const p=el("p","Ölçümler: NOAA, Meteostat, IEM ve Deutscher Wetterdienst. Modeller: Open-Meteo. ","quiet small");p.append(link("Kaynak ve lisanslar",REPO+"SOURCES.md"));root.append(p);
}
loadSite().then(d=>{site=d;const s=saved("meteo-station");if(s==="LTAC"||saved("meteo-place")==="LTAC"&&!s)station="LTAC";
 network();modelScores();update();observations();
 for(const id of ["lead","period"])$(id).addEventListener("change",trend);$("target-date").addEventListener("change",history);$("station").addEventListener("change",observations);
 // Charts are drawn for the visible width: redraw when a section opens or the window changes.
 document.querySelectorAll("details.more").forEach(x=>x.addEventListener("toggle",()=>{if(x.open&&x.contains($("observations")))observations()}));
 let w=innerWidth,t;addEventListener("resize",()=>{if(innerWidth===w)return;w=innerWidth;clearTimeout(t);t=setTimeout(()=>{update();observations()},200)});
}).catch(e=>{console.error(e);$("claim").textContent="Sonuçlar yüklenemedi. Sayfayı yenileyin."});
