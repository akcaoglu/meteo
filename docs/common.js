"use strict";
// Shared by all pages: formatting, theme, weather icons, tables, charts, data.
const $=id=>document.getElementById(id),REPO="https://github.com/akcaoglu/meteo/blob/main/";
const num=x=>typeof x==="number"&&Number.isFinite(x);
const fmt=(x,n=1)=>num(x)?x.toLocaleString("tr-TR",{maximumFractionDigits:n}).replace(/^-/,"−").replace(/^−0$/,"0"):"—";
const deg=(x,n=1)=>num(x)?fmt(x,n)+"°":"—",pct=x=>num(x)?"%"+fmt(x*100,0):"—";
const el=(tag,txt,cls)=>{const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;if(cls)x.className=cls;return x};
const svg=(tag,attrs={},txt)=>{const e=document.createElementNS("http://www.w3.org/2000/svg",tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(txt!==undefined)e.textContent=txt;return e};
const link=(label,url)=>{const x=el("a",label);x.href=url;return x};
const clear=id=>{const x=$(id);x.replaceChildren();return x};
const when=(s,o)=>new Intl.DateTimeFormat("tr-TR",{timeZone:"UTC",...o}).format(new Date(s+"T12:00:00Z"));
const dayMonth=s=>when(s,{day:"numeric",month:"long"}),shortDate=s=>when(s,{day:"numeric",month:"short"}),weekday=s=>when(s,{weekday:"long"});
const localTime=(s,o)=>new Date(s).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul",...o});
const todayKey=()=>new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"});
const PLACES={cankaya:"Çankaya","17130":"Ankara Bölge",LTAC:"Esenboğa"},PLACE_LIST=["cankaya","17130","LTAC"].map(k=>[k,PLACES[k]]);
const saved=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch{return null}};
// Reports before 2.0 were written with decimal points.
const tidy=s=>(s||"").replace(/(\d)\.(\d)/g,"$1,$2").replace(/(^|\s)-(?=\d)/g,"$1−");
const loadSite=()=>fetch("data/site.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw Error("site data");return r.json()});

const themeSelect=$("theme");
function setTheme(v){if(v==="light"||v==="dark")document.documentElement.dataset.theme=v;else{v="system";delete document.documentElement.dataset.theme}themeSelect.value=v;saved("meteo-theme",v)}
setTheme(saved("meteo-theme"));themeSelect.addEventListener("change",()=>setTheme(themeSelect.value));

function choices(id,options,current,pick){
 const box=$(id);if(!box.children.length)for(const [value,label] of options){const b=el("button",label);b.type="button";b.dataset.value=value;b.addEventListener("click",()=>pick(value));box.append(b)}
 for(const b of box.children)b.setAttribute("aria-pressed",String(b.dataset.value===current));
}
// "Az bulutlu · gece don olası" -> sky text and a separate frost note.
function sky(text){const m=/^(.*?) · gece don( olası)?$/.exec(text||"");return m?{text:m[1],frost:m[2]?"Gece don olası":"Gece don"}:{text:text||"Bilinmiyor",frost:""}}
function weatherIcon(text){
 const s=text||"",n=svg("svg",{viewBox:"0 0 80 70",class:"icon","aria-hidden":"true"}),add=(t,a)=>n.append(svg(t,a));
 const snow=/(^|[\s;,.])kar(?=la |lı| yağış| olası|$|[\s;,.])/i.test(s),rain=/yağmur|sağanak|çisenti|donan yağış|yağış (ve|bekleniyor|ihtimali)/i.test(s),wet=snow||rain;
 const sun=!wet&&/açık|güneş|az bulut|parçalı/i.test(s),part=/az bulut|parçalı/i.test(s),fog=/sis|pus/i.test(s),cloud=wet||part||fog||/bulut|kapalı/i.test(s);
 if(sun){const cx=part?50:40,cy=part?24:35,r=part?11:14;add("circle",{cx,cy,r,style:"fill:var(--steppe)"});for(let i=0;i<8;i++){const a=i*Math.PI/4;add("line",{x1:cx+(r+5)*Math.cos(a),y1:cy+(r+5)*Math.sin(a),x2:cx+(r+10)*Math.cos(a),y2:cy+(r+10)*Math.sin(a),style:"stroke:var(--steppe)","stroke-width":3.5,"stroke-linecap":"round"})}}
 if(cloud){const y=wet||fog?-6:4;add("path",{transform:"translate(0 "+y+")",d:"M21 49h36a11 11 0 0 0 1-22 17 17 0 0 0-32-1 12 12 0 0 0-5 23Z",style:"fill:var(--cloud);stroke:var(--surface)","stroke-width":2})}
 const flake=(x,y,r)=>{for(let i=0;i<3;i++){const a=i*Math.PI/3+Math.PI/6;add("line",{x1:x-r*Math.cos(a),y1:y-r*Math.sin(a),x2:x+r*Math.cos(a),y2:y+r*Math.sin(a),style:"stroke:var(--frost)","stroke-width":r>8?3.5:2.2,"stroke-linecap":"round"})}};
 if(rain)for(const x of snow?[28,40]:[28,40,52])add("line",{x1:x,y1:51,x2:x-4,y2:61,style:"stroke:var(--frost)","stroke-width":3.8,"stroke-linecap":"round"});
 if(snow)for(const x of rain?[54]:[27,41,55])flake(x,57,5);
 if(fog)for(const y of [52,60])add("line",{x1:20,x2:60,y1:y,y2:y,style:"stroke:var(--cloud)","stroke-width":3.5,"stroke-linecap":"round"});
 if(!sun&&!cloud){if(/don|soğuk/i.test(s))flake(40,35,20);else add("line",{x1:28,x2:52,y1:35,y2:35,style:"stroke:var(--cloud)","stroke-width":5,"stroke-linecap":"round"})}
 return n;
}
// numeric = indexes of right-aligned columns
function table(root,heads,rows,numeric=[]){
 const wrap=el("div",undefined,"scroll"),t=el("table"),h=el("tr"),b=el("tbody"),head=el("thead"),cls=i=>numeric.includes(i)?"n":undefined;
 wrap.tabIndex=0;wrap.setAttribute("role","region");wrap.setAttribute("aria-label",heads.join(", ")+" tablosu");
 heads.forEach((x,i)=>{const c=el("th",x,cls(i));c.scope="col";h.append(c)});head.append(h);
 for(const r of rows){const tr=el("tr");r.forEach((v,i)=>tr.append(el("td",String(v),cls(i))));b.append(tr)}
 t.append(head,b);wrap.append(t);root.append(wrap);
}
const DASH=["none","7 5","2 5","12 4 2 4","none","4 4"];
function lineChart(root,rows,series,{unit="°",empty="Karşılaştırılacak ölçüm henüz yok.",zero=true}={}){
 root.replaceChildren();const values=rows.flatMap(r=>series.map(s=>r[s.key])).filter(num);
 if(!values.length){root.append(el("p",empty,"quiet"));return}
 const w=Math.max(280,root.clientWidth||640),h=w<500?230:300,l=44,r=14,t=12,b=34;
 let lo=Math.floor(Math.min(...values)),hi=Math.ceil(Math.max(...values));if(zero){lo=Math.min(0,lo);hi=Math.max(1,hi)}if(hi===lo)hi++;
 const step=[1,2,5,10,20].find(s=>(hi-lo)/s<=5)||50;lo=Math.floor(lo/step)*step;hi=Math.ceil(hi/step)*step;
 const x=i=>l+(w-l-r)*(rows.length===1?.5:i/(rows.length-1)),y=v=>t+(hi-v)/(hi-lo)*(h-t-b);
 const c=svg("svg",{viewBox:`0 0 ${w} ${h}`,role:"img","aria-label":series.map(s=>s.label).join(", ")+". Değerler grafiğin altındaki tabloda."});
 for(let v=lo;v<=hi;v+=step)c.append(svg("line",{x1:l,x2:w-r,y1:y(v),y2:y(v),class:"grid"}),svg("text",{x:l-8,y:y(v)+4,"text-anchor":"end"},fmt(v)+unit));
 const every=Math.max(1,Math.ceil(rows.length/(w<500?4:8)));
 rows.forEach((row,i)=>{if(i===rows.length-1||i%every===0&&rows.length-1-i>=every*.8)c.append(svg("text",{x:x(i),y:h-8,"text-anchor":i===0?"start":i===rows.length-1?"end":"middle"},row.label||shortDate(row.date)))});
 const legend=el("div",undefined,"legend");
 series.forEach((s,j)=>{
  const color="stroke:"+s.color,width=s.strong?4:2.5;let prev=null;
  rows.forEach((row,i)=>{const v=row[s.key];if(!num(v)){prev=null;return}
   if(prev&&!row.gap)c.append(svg("line",{x1:x(prev.i),y1:y(prev.v),x2:x(i),y2:y(v),style:color,"stroke-width":width,"stroke-dasharray":DASH[j%6],"stroke-linecap":"round"}));
   const p=svg("circle",{cx:x(i),cy:y(v),r:rows.length<35?(s.strong?5:3.5):2,style:"fill:"+s.color});p.append(svg("title",{},`${row.label||dayMonth(row.date)}, ${s.label}: ${fmt(v)}${unit}`));c.append(p);prev={i,v}});
  const item=el("span"),mark=svg("svg",{viewBox:"0 0 30 10","aria-hidden":"true"});mark.append(svg("line",{x1:1,x2:29,y1:5,y2:5,style:color,"stroke-width":width,"stroke-dasharray":DASH[j%6]}));item.append(mark,document.createTextNode(s.label));legend.append(item)});
 root.append(legend,c);
 const more=el("details",undefined,"more"),inner=el("div");more.append(el("summary","Tablo olarak göster"),inner);
 table(inner,["",...series.map(s=>s.label)],rows.map(row=>[row.label||dayMonth(row.date),...series.map(s=>num(row[s.key])?fmt(row[s.key])+unit:"—")]),series.map((_,i)=>i+1));root.append(more);
}
