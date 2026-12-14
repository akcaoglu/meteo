"use strict";
const $=id=>document.getElementById(id), repo="https://github.com/akcaoglu/meteo/blob/main/";
const num=x=>typeof x==="number"&&Number.isFinite(x), fmt=(x,n=1)=>num(x)?x.toLocaleString("tr-TR",{maximumFractionDigits:n}):"—", pct=x=>num(x)?fmt(x*100,0)+"%":"—";
const el=(tag,txt,cls)=>{const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;if(cls)x.className=cls;return x};
const link=(label,url)=>{const x=el("a",label);if(typeof url==="string"&&/^https:\/\//.test(url))x.href=url;return x};
const clear=(id)=>{const x=$(id);x.replaceChildren();return x};
const dayfmt=s=>new Intl.DateTimeFormat("tr-TR",{weekday:"short",day:"numeric",month:"short",timeZone:"UTC"}).format(new Date(s+"T12:00:00Z"));
const val=(x,r)=>num(x)?fmt(x)+"°":Array.isArray(r)?fmt(r[0])+"…"+fmt(r[1])+"°":"—";
const svg=(tag,attrs={},txt)=>{const e=document.createElementNS("http://www.w3.org/2000/svg",tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(txt!==undefined)e.textContent=txt;return e};
function plot(id,rows,series,unit){
 const root=clear(id),valid=rows.flatMap(r=>series.flatMap(s=>{const v=s.get(r);return Array.isArray(v)?v.filter(num):num(v)?[v]:[]}));
 if(!valid.length){root.append(el("p","Grafik için henüz yeterli ölçüm yok.","muted"));return}
 const lo=Math.floor(Math.min(0,...valid)),hi=Math.ceil(Math.max(1,...valid)),pos=v=>100*(v-lo)/(hi-lo);
 const grid=el("div",undefined,"chart-grid");
 for(const r of rows){const row=el("div",undefined,"chart-row"),items=el("div",undefined,"chart-series");row.append(el("div",r.label,"chart-date"),items);
 series.forEach((s,j)=>{const v=s.get(r),pair=Array.isArray(v)&&v.length===2&&v.every(num)?v:num(v)?[v,v]:null,c=j===0?"cool":"warm",item=el("div",undefined,"chart-item"),track=el("div",undefined,"track");
 track.setAttribute("aria-hidden","true");
 if(pair){const bar=el("span",undefined,"segment "+c);const a=pos(Array.isArray(v)?pair[0]:id==="error-chart"?0:pair[0]),b=pos(pair[1]);bar.style.left=Math.min(98,Math.min(a,b))+"%";bar.style.width=Math.max(0,Math.abs(b-a))+"%";track.append(bar)}
 item.append(el("span",j===0?"En düşük":"En yüksek","chart-label"),track,el("span",pair?(pair[0]===pair[1]?fmt(pair[0]):fmt(pair[0])+"…"+fmt(pair[1]))+unit:"—","chart-value "+c));items.append(item);
 });grid.append(row)}
 root.append(grid);
}
let data;
function weatherIcon(s,large=false){
 const n=svg("svg",{viewBox:"0 0 80 70",class:large?"featured-icon":"weather-icon","aria-hidden":"true"});
 const unknown=/yetersiz|bilinmiyor|veri yok|^soğuk|^gece don|^yağış az|^yağış miktarı|^yağış bekleniyor/i.test(s),snow=/(^|[\s;,.])kar(?:la|lı| yağışı| ihtimali|$|[\s;,.])/i.test(s),rain=/yağmur|sağanak/i.test(s),clearSky=/açık|güneş|az bulut/i.test(s)&&!rain&&!snow,part=/parçalı|az bulut/i.test(s);
 const add=(t,a)=>n.append(svg(t,a));
 if(/don ihtimali|don riski|^soğuk/i.test(s)){
   add("path",{d:"M36 12a5 5 0 0 1 10 0v29a12 12 0 1 1-10 0Z",fill:"#e3ecfa",stroke:"#5077ac","stroke-width":2.5});
   add("path",{d:"M41 29v21",stroke:"#2865bb","stroke-width":5,"stroke-linecap":"round"});add("circle",{cx:41,cy:51,r:6,fill:"#2865bb"});
   for(let i=0;i<3;i++){const a=i*Math.PI/3;add("line",{x1:61-8*Math.cos(a),y1:20-8*Math.sin(a),x2:61+8*Math.cos(a),y2:20+8*Math.sin(a),stroke:"#537fb9","stroke-width":2,"stroke-linecap":"round"})}return n;
 }
 if(/^yağış az|^yağış miktarı|^yağış bekleniyor/i.test(s)){add("path",{d:"M40 12C34 23 22 35 22 44a18 18 0 0 0 36 0c0-9-12-21-18-32Z",fill:"#b6d1f6",stroke:"#487abb","stroke-width":2});add("path",{d:"M30 43q0 9 8 11",fill:"none",stroke:"#fff","stroke-width":3,"stroke-linecap":"round"});return n}
 if(unknown){add("circle",{cx:40,cy:35,r:19,fill:"none",stroke:"#91a9bb","stroke-width":2,"stroke-dasharray":"4 5"});n.append(svg("text",{x:40,y:42,"text-anchor":"middle",fill:"#b9ccd9","font-size":22},"?"));return n}
 if(clearSky||part){const cx=part?46:40,cy=part?25:35;add("circle",{cx,cy,r:12,fill:"#ffc477"});for(let i=0;i<8;i++){const a=i*Math.PI/4;add("line",{x1:cx+17*Math.cos(a),y1:cy+17*Math.sin(a),x2:cx+22*Math.cos(a),y2:cy+22*Math.sin(a),stroke:"#ffc477","stroke-width":2.5,"stroke-linecap":"round"})}if(clearSky&&!part)return n}
 add("path",{d:"M21 49h36a11 11 0 0 0 1-22 17 17 0 0 0-32-1 12 12 0 0 0-5 23Z",fill:part?"#cce9f2":"#a7c7de",stroke:"#e0f0f9","stroke-width":1.5,"stroke-linejoin":"round"});
 if(rain){for(const x of (snow?[28]:[28,40,52]))add("path",{d:"M"+x+" 54l-4 8",stroke:"#86c9ff","stroke-width":3,"stroke-linecap":"round"})}
 if(snow){for(const x of (rain?[43,56]:[28,42,56])){add("path",{d:"M"+(x-4)+" 59h8 M"+x+" 55v8 M"+(x-3)+" 56l6 6 M"+(x+3)+" 56l-6 6",stroke:"#e0f5ff","stroke-width":1.5,"stroke-linecap":"round"})}}
 if(/sis/i.test(s))for(const y of [54,60])add("line",{x1:22,x2:58,y1:y,y2:y,stroke:"#c2d4e3","stroke-width":2,"stroke-linecap":"round"});
 return n
}
const longDay=s=>new Intl.DateTimeFormat("tr-TR",{weekday:"long",day:"numeric",month:"long",timeZone:"UTC"}).format(new Date(s+"T12:00:00Z"));
const rainText=d=>num(d.rain_probability)?pct(d.rain_probability):num(d.rain_mm)?fmt(d.rain_mm)+" mm":"—";
const modelAgreement=d=>{if(d.model_agreement)return d.model_agreement;const ranges=[d.tmin_range,d.tmax_range].filter(a=>Array.isArray(a)&&a.length===2&&a.every(num));if(ranges.length!==2||d.model_count<2)return "—";const width=Math.max(...ranges.map(a=>a[1]-a[0]));return width<=2?"Yakın":width<=4?"Farklı":"Belirgin fark"};
function showDay(r,d){
 const f=clear("featured"),top=el("div",undefined,"featured-top"),left=el("div");
 left.append(el("p",longDay(d.date)+" · Tahmin","featured-date"),el("p",val(d.tmax,d.tmax_range),"featured-temp warm"),el("p","En düşük "+val(d.tmin,d.tmin_range),"featured-min cool"));
 top.append(left,weatherIcon(d.weather||"",true));left.append(el("p",d.weather,"featured-weather"));f.append(top);
 const facts=el("div",undefined,"featured-facts");
 for(const [name,value] of [["Yağış ihtimali",num(d.rain_probability)?pct(d.rain_probability):"—"],["Model uyumu",modelAgreement(d)],["Rüzgar",num(d.wind_kmh)?fmt(d.wind_kmh)+" km/sa "+(d.wind_direction||""):"—"],["Yağış miktarı",num(d.rain_mm)?fmt(d.rain_mm)+" mm":"Veri yok"]]){const a=el("div",undefined,"fact");a.append(el("small",name),el("strong",value));facts.append(a)}
 f.append(facts);document.querySelectorAll(".day").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.date===d.date)));
}
function renderRun(r){
 const today=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"}),status=$("status"),isOld=r.issued_date<today,selected=r.id!==data.runs[0].id;
 status.textContent=(selected?"Arşiv raporu":isOld?"Son yayın":"Yayın tarihi")+" · "+new Intl.DateTimeFormat("tr-TR",{dateStyle:"long",timeZone:"UTC"}).format(new Date(r.issued_date+"T12:00:00Z"))+(r.revision?" · Akşam güncellemesi":r.status==="deneme"?" · İlk rapor":"");
 const sum=clear("summary");sum.append(el("p",r.summary));const evidence=r.aprs;if(evidence){const label={used:"Yerel gözlemler kullanıldı",limited:"Yerel gözlemler sınırlı kullanıldı",unavailable:"Yerel ölçüm doğrulanamadı"}[evidence.status];sum.append(el("p",label,"muted"))}const review=(data.reviews||{})[r.id];if(r.status==="deneme"&&!r.revision)sum.append(el("p","İlk rapor, sınırlı veriyle hazırlandı.","muted"));if(!selected&&isOld)sum.append(el("p","Bugün için yeni rapor henüz yayımlanmadı.","muted"));
 $("hero-report").href=repo+r.report;$("forecast-title").textContent=selected||isOld?"7 günlük görünüm":"7 günlük tahmin";
 const cards=clear("cards");
 for(const d of r.days){const a=el("button",undefined,"day");a.type="button";a.dataset.date=d.date;a.setAttribute("aria-pressed","false");a.append(el("span",dayfmt(d.date),"day-date"),weatherIcon(d.weather||""));const t=el("span",undefined,"temp");for(const [name,value,cls] of [["Maks.",val(d.tmax,d.tmax_range),"warm"],["Min.",val(d.tmin,d.tmin_range),"cool"]]){const part=el("span",undefined,cls);part.append(el("small",name),document.createTextNode(value));t.append(part)}a.append(t,el("span",d.weather,"condition"),el("span","Yağış: "+rainText(d),"rain"));a.setAttribute("aria-label",longDay(d.date)+", "+d.weather+", en yüksek "+val(d.tmax,d.tmax_range)+", en düşük "+val(d.tmin,d.tmin_range));a.setAttribute("aria-controls","featured");a.addEventListener("click",()=>{showDay(r,d);if(window.matchMedia("(max-width:700px)").matches){const f=$("featured");if(f.getBoundingClientRect().bottom>window.innerHeight)f.scrollIntoView({block:"nearest",behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"})}});cards.append(a)}
 showDay(r,r.days[0]);
 const hero=clear("hero-day"),valid=r.days.filter(d=>num(d.tmin)||Array.isArray(d.tmin_range)),frost=valid.filter(d=>num(d.tmin)?d.tmin<0:d.tmin_range[0]<0),rain=r.days.filter(d=>num(d.rain_mm)),counts=r.days.map(d=>d.model_count).filter(num);
 hero.append(el("h3","Haftanın görünümü"));
 const facts=el("div",undefined,"featured-facts");
 for(const [name,value] of [["Don riski bulunan gün",valid.length?frost.length+" / "+valid.length:"—"],["En yüksek günlük yağış",rain.length?fmt(Math.max(...rain.map(d=>d.rain_mm)))+" mm":"—"],["Model sayısı",counts.length?(Math.min(...counts)===Math.max(...counts)?String(counts[0]):Math.min(...counts)+"–"+Math.max(...counts)):"—"],["Yerel ölçüm",r.aprs?.status==="used"?"Kullanıldı":r.aprs?.status==="limited"?"Sınırlı":"Doğrulanmadı"]]){const a=el("div",undefined,"fact");a.append(el("small",name),el("strong",value));facts.append(a)}hero.append(facts);hero.append(el("p","Don riski: beklenen en düşük sıcaklık 0 °C’nin altında.","muted"));

 plot("temperature-chart",r.days.map(d=>({...d,label:dayfmt(d.date)})),[{label:"En düşük",color:"#86c9ff",get:d=>d.tmin_range||d.tmin},{label:"En yüksek",color:"#ffc17d",get:d=>d.tmax_range||d.tmax}],"°");
 if(typeof renderWeek==="function")renderWeek(r);
 const detail=clear("report-detail");if(evidence)detail.append(el("p",evidence.summary),el("p",evidence.effect));if(review&&!r.revision)detail.append(el("p",review.summary),el("p",review.effect));if(r.original_report)detail.append(link("İlk rapor (güncelleme öncesi) ↗",repo+r.original_report));detail.append(el("p",r.limitations,"muted"),link("Raporun tamamı ↗",repo+r.report));for(const s of r.sources||[]){const p=el("p");p.append(link(s.label,s.url));detail.append(p)}
}
function table(root,heads,rows){const wrap=el("div",undefined,"table-scroll"),t=el("table"),thead=el("thead"),tr=el("tr");heads.forEach(h=>tr.append(el("th",h)));thead.append(tr);t.append(thead);const body=el("tbody");rows.forEach(row=>{const line=el("tr");row.forEach(v=>line.append(el("td",String(v))));body.append(line)});t.append(body);wrap.append(t);root.append(wrap)}
function renderMetrics(){
 const m=data.metrics,period=$("period").value,rows=period==="all"?m.all:m.rolling[period],one=rows.find(x=>x.lead===1),seven=rows.find(x=>x.lead===7);
 const three=rows.find(x=>x.lead===3);const cutoff=period==="all"?"0000":new Date(Date.parse(data.asof+"T00:00:00Z")-Number(period)*86400000).toISOString().slice(0,10);const matched=m.daily.filter(r=>r.date>=cutoff&&(num(r.tmin)&&num(r.tmin_observed)||num(r.tmax)&&num(r.tmax_observed)));const unique=new Set(matched.map(r=>r.date)).size;const any=rows.some(r=>r.observed);
 const k=clear("kpis");
 $("performance").classList.toggle("no-matches",!any);$("performance-state").classList.toggle("empty-state",!any);
 $("performance-state").textContent=rows.some(r=>r.observed)?"Yalnızca ölçümü doğrulanmış günler hesaba katılır. Düşük hata daha iyi tahmin demektir.":"Çankaya için henüz doğrulanmış tahmin–ölçüm eşleşmesi yok.";
 for(const [label,value,n] of [["1 gün önce · en yüksek sıcaklık hatası",fmt(one.tmax.mae)+" °C",one.tmax.n],["3 gün önce · en yüksek sıcaklık hatası",fmt(three.tmax.mae)+" °C",three.tmax.n],["7 gün önce · en yüksek sıcaklık hatası",fmt(seven.tmax.mae)+" °C",seven.tmax.n],["Ölçümü bulunan günler",String(unique),unique]]){const a=el("div",undefined,"kpi"),last=label==="Ölçümü bulunan günler";a.append(el("small",label),el("strong",n||last?value:"—",n||last?"":"empty"),el("small",last?"Seçili dönem":n?n+" karşılaştırma":"Ölçüm bekleniyor"));k.append(a)}
 plot("error-chart",rows.map(r=>({...r,label:r.lead+". gün"})),[{label:"En düşük",color:"#86c9ff",get:r=>r.tmin.mae},{label:"En yüksek",color:"#ffc17d",get:r=>r.tmax.mae}],"°");
 const body=$("scores").querySelector("tbody");body.replaceChildren();
 const extra=clear("extra"),cal=clear("calibration");$("scores").closest("details").hidden=!any;
 if(!any){cal.append(el("p","Ölçüm birikince değerlendirilecek.","muted"));return}
 for(const r of rows.filter(r=>r.observed)){const tr=el("tr");[r.lead+" gün",r.due+" / "+r.observed,fmt(r.tmin.mae)+" / "+r.tmin.n,fmt(r.tmax.mae)+" / "+r.tmax.n,fmt(r.tmin.bias),fmt(r.tmax.rmse),fmt(r.rain.brier,3)+" / "+r.rain.n,fmt(r.frost.brier,3)+" / "+r.frost.n].forEach(x=>tr.append(el("td",x)));body.append(tr)}
 const local=m.local_comparison||[];extra.append(el("h3","Yerel gözlemlerin tahmine katkısı"));if(local.some(r=>r.tmin.n||r.tmax.n))table(extra,["Gün","Min. APRS ile / yalnız model (n)","Maks. APRS ile / yalnız model (n)"],local.map(r=>[r.lead,fmt(r.tmin.with_aprs_mae)+" / "+fmt(r.tmin.baseline_mae)+" ("+r.tmin.n+")",fmt(r.tmax.with_aprs_mae)+" / "+fmt(r.tmax.baseline_mae)+" ("+r.tmax.n+")"]));else extra.append(el("p","Henüz iki yöntemi karşılaştırmak için yeterli ölçüm yok.","muted"));extra.append(el("p","MAE: ortalama mutlak hata; RMSE: büyük hatalara duyarlı hata ölçüsü; bias: sistematik sapma. Brier: olasılık tahmini hatası. n: karşılaştırma sayısı.","muted"));
 table(extra,["Ufuk","Min. RMSE","Maks. bias","Min./maks. kapsama (n)","Maks. referans MAE / n","Maks. MAE skill","Yağış BSS","Yağış POD/FAR/CSI","Don POD/FAR/CSI","Yağış mm MAE / n","Rüzgar MAE / n"],rows.filter(r=>r.observed).map(r=>[r.lead,fmt(r.tmin.rmse),fmt(r.tmax.bias),pct(r.tmin.range_coverage)+" ("+r.tmin.range_n+") / "+pct(r.tmax.range_coverage)+" ("+r.tmax.range_n+")",fmt(r.tmax.reference_mae)+" / "+r.tmax.paired_n,pct(r.tmax.mae_skill),fmt(r.rain.brier_skill,3),[r.rain.pod,r.rain.far,r.rain.csi].map(pct).join(" / "),[r.frost.pod,r.frost.far,r.frost.csi].map(pct).join(" / "),fmt(r.rain_mm.mae)+" / "+r.rain_mm.n,fmt(r.wind_kmh.mae)+" / "+r.wind_kmh.n]));
 extra.append(el("h3","Aylık gelişim (tüm ufuklar, örneklem karışımı değişebilir)"));table(extra,["Ay","Min. MAE / n","Maks. MAE / n","Yağış Brier / n"],m.monthly.filter(r=>r.observed).map(r=>[r.month,fmt(r.tmin.mae)+" / "+r.tmin.n,fmt(r.tmax.mae)+" / "+r.tmax.n,fmt(r.rain.brier,3)+" / "+r.rain.n]));
 cal.append(el("p","Karşılaştırılan sıcaklık günleri: "+m.unique_observation_days+". Yeni yöntemler önce geçmiş verilerle sınanır, daha iyi sonuç verdiği doğrulanırsa kullanılır."));
 if(!m.calibration.length)cal.append(el("p","Yöntemi değerlendirmek için henüz yeterli ölçüm yok.","muted"));else table(cal,["Referans","Değişken","Ufuk","Test n","Ham MAE","Düzeltilmiş MAE","Durum"],m.calibration.map(c=>[c.reference,c.field,c.lead,c.n,fmt(c.raw_mae),fmt(c.corrected_mae),c.status==="review_candidate"?"İnceleme adayı":"Yetersiz veri / kazanç yok"]));
}
function renderHistory(){const root=clear("history"),date=$("target-date").value;const rows=data.metrics.daily.filter(r=>r.date===date).sort((a,b)=>b.lead-a.lead);if(!rows.length){root.append(el("p","Henüz karşılaştırmaya hazır geçmiş tahmin yok.","muted"));return}table(root,["Yayın","Ufuk","Min. tahmin / ölçüm","Maks. tahmin / ölçüm","Yağış olasılığı / ölçüm mm"],rows.map(r=>[r.issue,r.lead,fmt(r.tmin)+" / "+fmt(r.tmin_observed),fmt(r.tmax)+" / "+fmt(r.tmax_observed),pct(r.rain_probability)+" / "+fmt(r.rain_observed)]))}

function renderReference(){
 const r=data.reference_network||{},box=clear("reference-data"),scores=clear("reference-scores");
 box.append(el("p","Model tahminleri ve gerçek havalimanı ölçümleri birbirinden ayrı tutulur."));
 if(r.status){box.append(el("p","Son veri taraması: "+new Date(r.status.checked_at).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul"}),"muted"));table(box,["Kaynak","Durum"],r.status.sources.map(s=>[s.source,({available:"Veri alındı",retained:"Önceki kayıt korundu",failed:"Erişilemedi",empty:"Kayıt yok"})[s.status]||s.status]))}else box.append(el("p","Henüz otomatik veri taraması sonucu yok.","muted"));
 const models=r.current_models||[];
 if(models.length){box.append(el("h3","Çankaya için model tahminleri (°C)"));table(box,["Tarih",...models.map(m=>m.model)],models[0].days.map(d=>[d.date,...models.map(m=>{const v=m.days.find(x=>x.date===d.date);return v?fmt(v.tmin)+" / "+fmt(v.tmax):"—"})]));box.append(link("Model verileri: Open-Meteo (CC BY 4.0)","https://open-meteo.com/"))}
 scores.append(el("p","Ankara Bölge, Esenboğa ve Etimesgut: her istasyon kendi konumundaki model tahminiyle karşılaştırılır. Bu sonuçlar Çankaya puanı değildir."));
 if(r.quality_days)table(scores,["İstasyon","Kalite kontrolünden geçen gün","Son gün"],Object.entries(r.quality_days).map(([s,n])=>[s,n,r.latest[s]||"—"]));
 if(r.scores&&r.scores.length)table(scores,["İstasyon","Gün önce","Değişken","Model","MAE / n","Üç model ortak MAE / n"],r.scores.map(x=>[x.station,x.lead,x.field==="tmin"?"En düşük":"En yüksek",x.model,fmt(x.mae)+" / "+x.n,fmt(x.common_mae)+" / "+x.common_n]));else scores.append(el("p","Henüz vadesi gelmiş, eşleşmiş model tahmini ve ölçüm yok.","muted"));
 scores.append(link("Gözlem arşivi: Iowa Environmental Mesonet","https://mesonet.agron.iastate.edu/request/download.phtml?network=TR__ASOS"));
}

const theme=$("theme");
function setTheme(value){if(value==="light"||value==="dark")document.documentElement.dataset.theme=value;else delete document.documentElement.dataset.theme;theme.value=value;try{localStorage.setItem("meteo-theme",value)}catch{}}
let preference="system";try{const s=localStorage.getItem("meteo-theme");if(["system","light","dark"].includes(s))preference=s}catch{}setTheme(preference);theme.addEventListener("change",()=>setTheme(theme.value));

fetch("data/site.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw Error("veri");return r.json()}).then(d=>{data=d;if(!d.runs.length)throw Error("rapor yok");const s=$("run-select"),archive=clear("archive-list");for(const r of d.runs){const opt=el("option",r.issued_date+(r.revision?" · akşam güncellemesi":r.status==="deneme"?" · ilk rapor":""));opt.value=r.id;s.append(opt);const a=link(undefined,repo+r.report);a.className="archive-row";a.dataset.date=r.issued_date;a.append(el("strong",longDay(r.issued_date)+" "+r.issued_date.slice(0,4)+" ↗"),el("span",r.summary));archive.append(a)}s.addEventListener("change",()=>renderRun(d.runs.find(r=>r.id===s.value)));renderRun(d.runs[0]);if(typeof showBackup==="function")showBackup(d.runs[0].issued_date);renderReference();if(typeof initLab==="function")initLab(d);$("period").addEventListener("change",renderMetrics);renderMetrics();const target=$("target-date");for(const date of [...new Set(d.metrics.daily.map(r=>r.date))].sort().reverse()){const option=el("option",date);option.value=date;target.append(option)}target.disabled=!target.options.length;target.closest("details").hidden=target.disabled;target.addEventListener("change",renderHistory);renderHistory()}).catch(()=>{$("status").textContent="Tahmin şu anda yüklenemiyor.";if(typeof showBackup==="function")showBackup("");clear("summary").append(link("Rapor arşivini aç ↗","https://github.com/akcaoglu/meteo/tree/main/reports"));clear("featured").append(el("p","Tahmin verisi kullanılamıyor.","muted"));clear("hero-day").append(el("p","Tahmin verisi kullanılamıyor."))});
