"use strict";
const $=id=>document.getElementById(id), repo="https://github.com/akcaoglu/meteo/blob/main/";
const num=x=>typeof x==="number"&&Number.isFinite(x), fmt=(x,n=1)=>num(x)?x.toLocaleString("tr-TR",{maximumFractionDigits:n}):"—", pct=x=>num(x)?"%"+fmt(x*100,0):"—";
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
let data,place="cankaya";
const placeInfo={cankaya:{name:"Çankaya",note:"Altı modelin ortancası. Bu noktada kamuya açık ölçüm yok, başarısı ölçülemiyor."},"17130":{name:"Ankara Bölge",note:"Keçiören'deki resmi istasyon, Çankaya noktasına yaklaşık 6 km. Kendi ölçümleriyle düzeltilir."},LTAC:{name:"Esenboğa",note:"Havalimanı, Çankaya noktasına yaklaşık 28 km. Kendi ölçümleriyle düzeltilir."}};
const placeRuns=()=>place==="cankaya"?data.runs:data.stations?.[place]?.runs||[];
const scorePlace=()=>place==="cankaya"?"17130":place;
const monthYear=s=>new Intl.DateTimeFormat("tr-TR",{month:"short",year:"numeric",timeZone:"UTC"}).format(new Date(s+"T12:00:00Z"));
const temp=v=>num(v)?fmt(v)+"°":"—";
function weatherIcon(s,large=false){
 const n=svg("svg",{viewBox:"0 0 80 70",class:large?"featured-icon":"weather-icon","aria-hidden":"true"});
 const frostNight=/· gece don/i.test(s),unknown=/yetersiz|bilinmiyor|veri yok|^soğuk|^gece don|^yağış az|^yağış miktarı|^yağış bekleniyor|^yağış beklenmiyor/i.test(s),snow=/(^|[\s;,.])kar(?:la|lı| yağış| ihtimali|$|[\s;,.])/i.test(s),rain=/yağmur|sağanak/i.test(s),clearSky=/açık|güneş|az bulut/i.test(s)&&!rain&&!snow,part=/parçalı|az bulut/i.test(s);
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
const rangeText=(a)=>Array.isArray(a)?fmt(a[0])+" … "+fmt(a[1])+"°":"—";
function facts(root,rows){const box=el("div",undefined,"featured-facts");for(const [name,value] of rows){const a=el("div",undefined,"fact");a.append(el("small",name),el("strong",value));box.append(a)}root.append(box)}
function showDay(r,d){
 const f=clear("featured"),top=el("div",undefined,"featured-top"),left=el("div");
 left.append(el("p",longDay(d.date)+" · "+(r.place||"Çankaya"),"featured-date"),el("p",val(d.tmax,d.tmax_range),"featured-temp warm"),el("p","En düşük "+val(d.tmin,d.tmin_range),"featured-min cool"),el("p",d.weather,"featured-weather"));
 top.append(left,weatherIcon(d.weather||"",true));f.append(top);
 const kind=d.precipitation_type&&d.rain_mm>0?" · "+d.precipitation_type:"";
 facts(f,[["Yağış olasılığı (≥ 1 mm)",pct(d.rain_probability)],["Yağış miktarı",num(d.rain_mm)?fmt(d.rain_mm)+" mm"+kind:"—"],["Don olasılığı",pct(d.frost_probability)],["Rüzgâr · hamle",num(d.wind_max_kmh)?fmt(d.wind_max_kmh,0)+" · "+fmt(d.gust_kmh,0)+" km/sa "+(d.wind_direction||""):"—"],["En düşük için aralık",rangeText(d.tmin_range)],["En yüksek için aralık",rangeText(d.tmax_range)]]);
 f.append(el("p",d.range_kind==="error80"?"Aralık: son bir yılda ölçümlerin %80'i tahminin bu kadar yakınında kaldı.":"Aralık: modellerin en düşük ve en yüksek değeri; olasılık aralığı değildir.","muted"));
 document.querySelectorAll(".day").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.date===d.date)));
}
function renderPlaces(){
 const box=clear("places");for(const id of ["cankaya","17130","LTAC"]){const info=placeInfo[id];if(id!=="cankaya"&&!data.stations?.[id]?.runs?.length)continue;const b=el("button",info.name,"place");b.type="button";b.setAttribute("aria-pressed",String(id===place));b.addEventListener("click",()=>{if(place!==id)setPlace(id)});box.append(b)}
}
function setPlace(id){
 place=id;$("title").textContent=placeInfo[id].name;$("place-note").textContent=placeInfo[id].note;try{localStorage.setItem("meteo-place",id)}catch{}
 renderPlaces();const s=$("run-select"),old=s.value;s.replaceChildren();for(const r of placeRuns()){const o=el("option",r.issued_date+(r.revision?" · güncelleme":r.status==="deneme"?" · ilk rapor":""));o.value=r.id;s.append(o)}
 const run=placeRuns().find(r=>r.id===old)||placeRuns()[0];s.value=run.id;renderRun(run);renderMetrics();renderHistory();if(typeof renderLab==="function"&&typeof labData!=="undefined"&&labData)renderLab();
}
function renderToday(r,isOld){
 const box=clear("today"),d=r.today;if(!d||isOld)return;
 box.append(weatherIcon(d.weather||"",false));const t=el("div");t.append(el("small","Bugün"),el("strong",temp(d.tmax)+" / "+temp(d.tmin)),el("span",d.weather+(num(d.rain_probability)?" · yağış "+pct(d.rain_probability):"")));box.append(t);
}
function renderRun(r){
 const today=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"}),isOld=r.issued_date<today,selected=r.id!==placeRuns()[0].id;
 const clock=r.issued_at?" "+new Date(r.issued_at).toLocaleTimeString("tr-TR",{timeZone:"Europe/Istanbul",hour:"2-digit",minute:"2-digit"}):"";
 $("status").textContent=(selected?"Arşiv raporu":isOld?"Son yayın":"Yayın")+" · "+new Intl.DateTimeFormat("tr-TR",{dateStyle:"long",timeZone:"UTC"}).format(new Date(r.issued_date+"T12:00:00Z"))+clock+(r.revision?" · güncelleme":r.status==="deneme"?" · ilk rapor":"");
 renderToday(r,isOld);const sum=clear("summary");sum.append(el("p",r.summary));if(!selected&&isOld)sum.append(el("p","Bugünün raporu henüz yayımlanmadı.","muted"));
 $("hero-report").href=repo+r.report;$("forecast-title").textContent=selected||isOld?"7 günlük görünüm":"7 günlük tahmin";
 const cards=clear("cards");
 for(const d of r.days){const a=el("button",undefined,"day");a.type="button";a.dataset.date=d.date;a.setAttribute("aria-pressed","false");a.append(el("span",dayfmt(d.date),"day-date"),weatherIcon(d.weather||""));const t=el("span",undefined,"temp");for(const [name,value,cls] of [["Maks.",val(d.tmax,d.tmax_range),"warm"],["Min.",val(d.tmin,d.tmin_range),"cool"]]){const part=el("span",undefined,cls);part.append(el("small",name),document.createTextNode(value));t.append(part)}
  const wet=num(d.rain_probability)?"Yağış "+pct(d.rain_probability)+(d.rain_mm>=.1?" · "+fmt(d.rain_mm)+" mm":""):num(d.rain_mm)?"Yağış "+fmt(d.rain_mm)+" mm":"Yağış —";
  a.append(t,el("span",d.weather,"condition"),el("span",wet,"rain"));a.setAttribute("aria-label",longDay(d.date)+", "+d.weather+", en yüksek "+val(d.tmax,d.tmax_range)+", en düşük "+val(d.tmin,d.tmin_range)+", "+wet);a.setAttribute("aria-controls","featured");
  a.addEventListener("click",()=>{showDay(r,d);if(window.matchMedia("(max-width:700px)").matches){const f=$("featured");if(f.getBoundingClientRect().bottom>window.innerHeight)f.scrollIntoView({block:"nearest",behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"})}});cards.append(a)}
 showDay(r,r.days[0]);
 const hero=clear("hero-day"),valid=r.days.filter(d=>num(d.tmin)||Array.isArray(d.tmin_range)),frost=valid.filter(d=>typeof d.frost_event==="boolean"?/gece don$/.test(d.weather)||d.frost_event&&!num(d.frost_probability):num(d.tmin)?d.tmin<0:d.tmin_range[0]<0),rain=r.days.filter(d=>num(d.rain_mm)),gust=r.days.filter(d=>num(d.gust_kmh)),counts=r.days.map(d=>d.model_count).filter(num),top=(a,f)=>a.reduce((x,y)=>f(y)>f(x)?y:x);
 hero.append(el("h3","Haftanın görünümü"));
 facts(hero,[["Don beklenen gece",valid.length?frost.length+" / "+valid.length:"—"],["En yağışlı gün",rain.length&&Math.max(...rain.map(d=>d.rain_mm))>0?dayfmt(top(rain,d=>d.rain_mm).date)+" · "+fmt(Math.max(...rain.map(d=>d.rain_mm)))+" mm":"Yok"],["En kuvvetli hamle",gust.length?dayfmt(top(gust,d=>d.gust_kmh).date)+" · "+fmt(Math.max(...gust.map(d=>d.gust_kmh)),0)+" km/sa":"—"],["Kullanılan model",counts.length?(Math.min(...counts)===Math.max(...counts)?String(counts[0]):Math.min(...counts)+"–"+Math.max(...counts)):"—"]]);
 plot("temperature-chart",r.days.map(d=>({...d,label:dayfmt(d.date)})),[{label:"En düşük",get:d=>d.tmin_range||d.tmin},{label:"En yüksek",get:d=>d.tmax_range||d.tmax}],"°");
 if(typeof renderWeek==="function")renderWeek(r);
 const detail=clear("report-detail");if(r.original_report)detail.append(link("Günün ilk raporu ↗",repo+r.original_report));detail.append(el("p",r.limitations,"muted"),link("Raporun tamamı ↗",repo+r.report));for(const s of r.sources||[]){const p=el("p");p.append(link(s.label,s.url));detail.append(p)}
}
function table(root,heads,rows){const wrap=el("div",undefined,"table-scroll"),t=el("table"),thead=el("thead"),tr=el("tr");heads.forEach(h=>tr.append(el("th",h)));thead.append(tr);t.append(thead);const body=el("tbody");rows.forEach(row=>{const line=el("tr");row.forEach(v=>line.append(el("td",String(v))));body.append(line)});t.append(body);wrap.append(t);root.append(wrap)}
function renderMetrics(){
 const id=scorePlace(),info=data.stations?.[id],field=$("score-field").value,cells=[1,2,3,4,5,6,7].map(k=>data.learning?.cells?.[id+"|"+k+"|"+field]).filter(c=>c&&num(c.mae));
 $("performance-place").textContent=(info?info.name+" · "+info.detail:"")+(place==="cankaya"?" (en yakın ölçüm noktası)":"");
 const state=$("performance-state"),k=clear("kpis"),chart=$("error-chart"),any=cells.length>0;$("performance").classList.toggle("no-matches",!any);state.classList.toggle("empty-state",!any);
 if(!any){state.textContent="Sınama sonucu henüz yok.";chart.replaceChildren()}
 else{
  state.textContent=(place==="cankaya"?"Çankaya'da kamuya açık ölçüm yok; sonuçlar Ankara Bölge istasyonuna aittir. ":"")+"Her gün yalnız o tarihte bilinebilen verilerle yeniden tahmin edildi ve gerçek ölçümle karşılaştırıldı.";
  for(const lead of [1,3,7]){const c=cells.find(x=>x.lead===lead);if(!c)continue;const active=c.status==="active",v=active?c.mae:c.median_mae,a=el("div",undefined,"kpi");a.append(el("small",lead+" gün önce"),el("strong","± "+fmt(v)+" °C"),el("small",active?"Eski yöntem "+fmt(c.median_mae)+" °C":"Düzeltme kapalı"));k.append(a)}
  const n=el("div",undefined,"kpi");n.append(el("small","Sınanan gün"),el("strong",String(cells[0].n)),el("small",monthYear(cells[0].first)+" – "+monthYear(cells[0].last)));k.append(n);
  lineChart(chart,cells.map(c=>({date:"D+"+c.lead,label:c.lead+". gün",now:c.status==="active"?c.mae:c.median_mae,old:c.median_mae,same:c.persistence_mae})),[{key:"now",label:"METEO",color:"var(--warm)"},{key:"old",label:"Eski yöntem (üç model ortancası)",color:"var(--cold)"},{key:"same",label:"Dünkü değer sürseydi",color:"var(--model3)"}]);
 }
 const live=clear("live-table"),rows=(info?.metrics?.all||[]).filter(r=>r.tmin.n||r.tmax.n);
 if(!rows.length)live.append(el("p","Yayımlanan tahminler ölçümle eşleştikçe burada görünür. Bu istasyonun ölçümleri yaklaşık beş gün gecikmeli gelir.","muted"));
 else table(live,["Gün önce","En düşük: hata / sapma (n)","En yüksek: hata / sapma (n)","Don olasılığı Brier (n)"],rows.map(r=>[r.lead,fmt(r.tmin.mae)+" / "+fmt(r.tmin.bias)+" ("+r.tmin.n+")",fmt(r.tmax.mae)+" / "+fmt(r.tmax.bias)+" ("+r.tmax.n+")",r.frost.n?fmt(r.frost.brier,2)+" ("+r.frost.n+")":"—"]));
 live.append(el("p","Gerçekten yayımlanmış tahminler; 28 Aralık 2026 öncesi eski yöntemdir. Hata: ortalama mutlak fark. Sapma: tahmin eksi ölçüm. Brier: 0 en iyidir.","muted"));
}
const historyDaily=()=>data.stations?.[scorePlace()]?.metrics.daily||[];
function renderHistory(){const root=clear("history"),date=$("target-date").value;const rows=historyDaily().filter(r=>r.date===date).sort((a,b)=>b.lead-a.lead);if(!rows.length){root.append(el("p","Henüz karşılaştırmaya hazır geçmiş tahmin yok.","muted"));return}table(root,["Yayın","Gün önce","En düşük: tahmin / ölçüm","En yüksek: tahmin / ölçüm"],rows.map(r=>[r.issue,r.lead,fmt(r.tmin)+" / "+fmt(r.tmin_observed),fmt(r.tmax)+" / "+fmt(r.tmax_observed)]))}

function renderReference(){
 const r=data.reference_network||{},box=clear("reference-data"),scores=clear("reference-scores");
 box.append(el("p","Model tahminleri ve gerçek havalimanı ölçümleri birbirinden ayrı tutulur."));
 if(r.status){box.append(el("p","Son veri taraması: "+new Date(r.status.checked_at).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul"}),"muted"));table(box,["Kaynak","Durum"],r.status.sources.map(s=>[s.source,({available:"Veri alındı",retained:"Önceki kayıt korundu",failed:"Erişilemedi",empty:"Kayıt yok"})[s.status]||s.status]))}else box.append(el("p","Henüz otomatik veri taraması sonucu yok.","muted"));
 const models=r.current_models||[];
 if(models.length){box.append(el("h3","Çankaya için model tahminleri (°C)"));table(box,["Tarih",...models.map(m=>m.model)],models[0].days.map(d=>[d.date,...models.map(m=>{const v=m.days.find(x=>x.date===d.date);return v?fmt(v.tmin)+" / "+fmt(v.tmax):"—"})]));box.append(link("Model verileri: Open-Meteo (CC BY 4.0)","https://open-meteo.com/"))}
 scores.append(el("p","Canlı arşivdeki ham model tahminleri, her istasyonun kendi ölçümüyle karşılaştırılır."));
 if(r.quality_days)table(scores,["İstasyon","Kalite kontrolünden geçen gün","Son gün"],Object.entries(r.quality_days).map(([s,n])=>[s,n,r.latest[s]||"—"]));
 if(r.scores&&r.scores.length)table(scores,["İstasyon","Gün önce","Değişken","Model","MAE / n","Ortak günlerde MAE / n"],r.scores.map(x=>[x.station,x.lead,x.field==="tmin"?"En düşük":"En yüksek",x.model,fmt(x.mae)+" / "+x.n,fmt(x.common_mae)+" / "+x.common_n]));else scores.append(el("p","Henüz vadesi gelmiş, eşleşmiş model tahmini ve ölçüm yok.","muted"));
 scores.append(link("Gözlem arşivi: Iowa Environmental Mesonet","https://mesonet.agron.iastate.edu/request/download.phtml?network=TR__ASOS"));
}

const theme=$("theme");
function setTheme(value){if(value==="light"||value==="dark")document.documentElement.dataset.theme=value;else delete document.documentElement.dataset.theme;theme.value=value;try{localStorage.setItem("meteo-theme",value)}catch{}}
let preference="system";try{const s=localStorage.getItem("meteo-theme");if(["system","light","dark"].includes(s))preference=s}catch{}setTheme(preference);theme.addEventListener("change",()=>setTheme(theme.value));

fetch("data/site.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw Error("veri");return r.json()}).then(d=>{
 data=d;if(!d.runs.length)throw Error("rapor yok");const archive=clear("archive-list");
 for(const r of d.archive||d.runs){const a=link(undefined,repo+r.report);a.className="archive-row";a.dataset.date=r.issued_date;a.append(el("strong",longDay(r.issued_date)+" "+r.issued_date.slice(0,4)+" ↗"),el("span",r.summary));archive.append(a)}
 let first="cankaya";try{const s=localStorage.getItem("meteo-place");if(d.stations?.[s]?.runs?.length)first=s}catch{}
 $("run-select").addEventListener("change",()=>renderRun(placeRuns().find(r=>r.id===$("run-select").value)));$("score-field").addEventListener("change",renderMetrics);
 if(typeof initLab==="function")initLab(d);setPlace(first);if(typeof showBackup==="function")showBackup(d.runs[0].issued_date);renderReference();
 const target=$("target-date");for(const date of [...new Set(["17130","LTAC"].flatMap(s=>(d.stations?.[s]?.metrics.daily||[]).map(r=>r.date)))].sort().reverse()){const o=el("option",date);o.value=date;target.append(o)}target.disabled=!target.options.length;target.closest("details").hidden=target.disabled;target.addEventListener("change",renderHistory);renderHistory()
}).catch(e=>{console.error(e);$("status").textContent="Tahmin şu anda yüklenemiyor.";if(typeof showBackup==="function")showBackup("");clear("summary").append(link("Rapor arşivini aç ↗","https://github.com/akcaoglu/meteo/tree/main/reports"));clear("featured").append(el("p","Tahmin verisi kullanılamıyor.","muted"));clear("hero-day").append(el("p","Tahmin verisi kullanılamıyor."))});
