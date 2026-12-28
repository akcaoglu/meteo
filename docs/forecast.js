"use strict";
let site,place="cankaya",wanted=null;
const NOTE={cankaya:"Çankaya’da kamuya açık ölçüm yok. Bu tahmin altı hava modelinin ortancasıdır; ne kadar tuttuğunu doğrudan ölçemiyoruz.","17130":"Ankara Bölge, Keçiören’deki resmi istasyondur ve Çankaya noktasına yaklaşık 6 km uzaktadır. Tahmin bu istasyonun ölçümleriyle düzeltilir.",LTAC:"Esenboğa havalimanı Çankaya noktasına yaklaşık 28 km uzaktadır. Tahmin havalimanının ölçümleriyle düzeltilir."};
const runs=()=>place==="cankaya"?site.runs:site.stations?.[place]?.runs||[];
const pair=a=>Array.isArray(a)&&a.length===2&&a.every(num)?a:null;
const low=d=>num(d.tmin)?d.tmin:pair(d.tmin_range)?.[0],high=d=>num(d.tmax)?d.tmax:pair(d.tmax_range)?.[1];
const between=a=>pair(a)?`${deg(a[0])} ile ${deg(a[1])}`:"—";
function setPlace(id){
 place=id;saved("meteo-place",id);choices("places",PLACE_LIST.filter(([k])=>k==="cankaya"||site.stations?.[k]?.runs?.length),place,setPlace);
 const list=runs();render(list.find(r=>r.id===wanted)||list[0]);
}
function render(r){
 const now=todayKey(),archived=r.id!==site.runs[0].id,old=r.issued_date<now;
 $("title").textContent=PLACES[place]+(archived?" için "+dayMonth(r.issued_date)+" tahmini":" hava tahmini");
 const box=clear("today"),d=r.today;
 if(d&&!old){const s=sky(d.weather),big=el("div",undefined,"big"),t=el("p",s.text,"today-text");big.append(el("span",deg(d.tmax,0)),el("span",deg(d.tmin,0)));big.setAttribute("role","img");big.setAttribute("aria-label",`Bugün en yüksek ${deg(d.tmax,0)}, en düşük ${deg(d.tmin,0)}`);t.append(el("span","Bugün, yağış olasılığı "+pct(d.rain_probability)));box.append(weatherIcon(s.text),big,t)}
 box.hidden=!box.children.length;
 $("summary").textContent=tidy(r.summary);
 const stamp=clear("stamp");stamp.append(document.createTextNode(`${dayMonth(r.issued_date)}${r.issued_at?", saat "+localTime(r.issued_at,{hour:"2-digit",minute:"2-digit"}):""} yayını. `),link("Rapor metni",REPO+r.report));
 if(archived)stamp.append(document.createTextNode(" "),link("Güncel tahmine dön","./"));
 renderWeek(r,old);renderTrust(r);
}
function renderWeek(r,old){
 const root=clear("week"),days=(r.today&&!old?[r.today]:[]).concat(r.days),lows=days.flatMap(d=>[low(d),pair(d.tmin_range)?.[0]]).filter(num),highs=days.flatMap(d=>[high(d),pair(d.tmax_range)?.[1]]).filter(num);
 if(!lows.length){root.append(el("p","Bu raporda sıcaklık değeri yok.","day-more"));return}
 const lo=Math.floor(Math.min(...lows))-1,hi=Math.ceil(Math.max(...highs))+1,pos=v=>100*(v-lo)/(hi-lo),zero=lo<0&&hi>0;
 const scale=el("div",undefined,"scale"),axis=el("div",undefined,"scale-track");scale.setAttribute("aria-hidden","true");
 const step=hi-lo>24?10:5;for(let v=Math.ceil(lo/step)*step;v<=hi;v+=step){if(pos(v)<4||pos(v)>96)continue;const s=el("span",v===0?"0° don sınırı":fmt(v)+"°",v===0?"zero":undefined);s.style.left=pos(v)+"%";axis.append(s)}
 scale.append(axis);root.append(scale);
 days.forEach(d=>{
  const a=low(d),b=high(d),s=sky(d.weather),more=el("details",undefined,"day"),sum=el("summary"),isToday=d===r.today;
  const name=el("div",isToday?"Bugün":weekday(d.date),"d-name");name.append(el("span",shortDate(d.date)));
  const cond=el("div",undefined,"d-sky"),txt=el("div",s.text);if(s.frost)txt.append(el("em",s.frost));cond.append(weatherIcon(d.weather),txt);
  const rain=el("div",undefined,"d-rain");if(num(d.rain_probability)){rain.append(el(d.rain_probability>=.2?"b":"span",pct(d.rain_probability)+" yağış"));if(d.rain_mm>=.1)rain.append(el("span",fmt(d.rain_mm)+" mm"))}else rain.append(el("span",num(d.rain_mm)?fmt(d.rain_mm)+" mm":"Yağış —"));
  const head=el("div",undefined,"d-head");head.append(name,cond,rain);
  const track=el("div",undefined,"track");track.setAttribute("aria-hidden","true");
  if(zero){const z=el("i",undefined,"zero");z.style.left=pos(0)+"%";track.append(z)}
  const from=pair(d.tmin_range)?.[0],to=pair(d.tmax_range)?.[1];
  if(num(from)&&num(to)){const x=el("i",undefined,"span");x.style.left=pos(from)+"%";x.style.width=pos(to)-pos(from)+"%";track.append(x)}
  if(num(a)&&num(b)){const x=el("i",undefined,"bar"),cut=b===a?(a<0?100:0):Math.max(0,Math.min(100,100*(0-a)/(b-a)));x.style.left=pos(a)+"%";x.style.width=pos(b)-pos(a)+"%";x.style.background=`linear-gradient(90deg,var(--frost) ${cut}%,var(--steppe) ${cut}%)`;track.append(x)}
  const lowBox=el("div",deg(a,0),"d-low"+(Math.round(a)<0?" below":"")),highBox=el("div",deg(b,0),"d-high"+(Math.round(b)<0?" below":""));
  lowBox.setAttribute("aria-label","En düşük "+deg(a,0));highBox.setAttribute("aria-label","En yüksek "+deg(b,0));lowBox.setAttribute("role","img");highBox.setAttribute("role","img");
  sum.append(head,lowBox,track,highBox,el("i",undefined,"chev"));more.append(sum,detail(d));root.append(more);
 });
 const key=clear("week-key"),item=(cls,style,text)=>{const x=el("span"),i=el("i",undefined,cls);if(style)i.style.background=style;x.append(i,document.createTextNode(text));key.append(x)};
 if(zero)item("","var(--frost)","0° altı");item("","var(--steppe)","0° üstü");if(days.some(d=>pair(d.tmin_range)))item("k-span","",days.some(d=>d.range_kind==="error80")?"Beklenen aralık":"Modellerin en uç değerleri");if(zero)item("k-zero","","Don sınırı");
}
function detail(d){
 const box=el("div",undefined,"day-more"),dl=el("dl",undefined,"facts"),add=(k,v)=>{if(v&&v!=="—"){const x=el("div");x.append(el("dt",k),el("dd",v));dl.append(x)}};
 add("En düşük",deg(low(d)));add("En yüksek",deg(high(d)));
 add("En düşük için aralık",between(d.tmin_range));add("En yüksek için aralık",between(d.tmax_range));
 add("Yağış olasılığı",pct(d.rain_probability));add("Yağış miktarı",num(d.rain_mm)?fmt(d.rain_mm)+" mm"+(d.rain_mm>0&&d.precipitation_type?" "+d.precipitation_type:""):"");
 add("Don olasılığı",pct(d.frost_probability));add("Rüzgâr",num(d.wind_max_kmh)?`${fmt(d.wind_max_kmh,0)} km/sa ${d.wind_direction||""}`.trim():"");add("En kuvvetli hamle",num(d.gust_kmh)?fmt(d.gust_kmh,0)+" km/sa":"");add("Bulutluluk",num(d.cloud)?"%"+fmt(d.cloud,0):"");add("Kullanılan model",num(d.model_count)?String(d.model_count):"");
 box.append(dl);
 const text=d.range_kind==="error80"?"Aralık, son bir yıldaki sınamada ölçümlerin yüzde 80’ini kapsadı.":pair(d.tmin_range)?"Aralık, modellerin verdiği en düşük ve en yüksek değerdir; olasılık göstermez.":"";
 box.append(el("p",(text+(num(d.rain_probability)?" Yağış olasılığı, günde en az 1 mm yağış içindir.":"")).trim(),"quiet small"));return box;
}
function renderTrust(r){
 const root=clear("trust"),id=place==="cankaya"?"17130":place,c=k=>site.learning?.cells?.[`${id}|1|${k}`],best=x=>x&&(x.status==="active"?x.mae:x.median_mae),a=best(c("tmin")),b=best(c("tmax"));
 root.append(el("p",NOTE[place]));
 if(num(a)&&num(b))root.append(el("p",`${place==="cankaya"?"En yakın ölçüm noktası olan Ankara Bölge’de":"Bu istasyonda"} yarının tahmini, geriye dönük sınamada en düşük sıcaklıkta ortalama ${fmt(a)} °C, en yüksekte ${fmt(b)} °C şaştı.`));
 const p=el("p");p.append(link("Doğruluk sonuçlarını incele","dogruluk.html"));root.append(p);
}
// Old single-page addresses keep working.
const moved={"#performance":"dogruluk.html","#lab":"dogruluk.html","#archive":"arsiv.html"}[location.hash];
if(moved)location.replace(moved);
wanted=new URLSearchParams(location.search).get("rapor");
loadSite().then(d=>{site=d;if(!d.runs.length)throw Error("no runs");const s=saved("meteo-place");setPlace(PLACES[s]&&(s==="cankaya"||d.stations?.[s]?.runs?.length)?s:"cankaya");if(!wanted)showBackup(d.runs[0].issued_date)})
.catch(e=>{console.error(e);$("summary").textContent="Tahmin yüklenemedi. Sayfayı yenileyin.";$("today").hidden=true;$("forecast").hidden=true;$("trust").closest("section").hidden=true;showBackup("")});
