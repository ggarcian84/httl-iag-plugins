/* ===== Generic PowerPoint kit in the IAG Transform slide format (PptxGenJS 4.0.1) =====
   Browser: <script src="https://cdn.jsdelivr.net/npm/pptxgenjs@4.0.1/dist/pptxgen.bundle.js"></script>  -> global PptxGenJS
   Node (tests): const PptxGenJS=require('pptxgenjs')

   const deck = createDeck(PptxGenJS, ASSETS, {footer:'Source: ...  |  EUR m'});
   deck.cover({title:'Title\nSecond line', fleet:'Subtitle in orange', line:'small grey line'});
   const s = deck.content('Section','Title','One headline sentence in orange');
   deck.table(s, rows, {y:1.2, colW:[...]});
   deck.stackedWithRows(s, {...});            // native stacked columns + rows aligned under every bar
   const blob = await deck.pptx.write({outputType:'blob'});   // browser;  'nodebuffer' in node

   ASSETS = {logoNeg, logoPos, icon, pattern}: data-URI PNGs (from assets/img). Render the SVG logos to PNG first.
   Rules: 10 x 5.625 in, Arial, template palette only, tables <= 9.1 in wide (colW must add up), <= 12-14 rows per slide.
*/
const PX={ink:'233038',orange:'F15D22',accInk:'F15D22',accDark:'F15D22',peach:'F9A477',peachL:'FDD9C4',slate:'415057',grey:'819095',lgrey:'C1D1D3',teal:'E0F2F3',tealL:'F3F6F6',white:'FFFFFF',red:'D64545'};
const PX_SERIES=['415057','F15D22','C1D1D3','F9A477','819095','233038','FDD9C4'];   // default categorical order (slate, orange, light grey, peach, grey, ink, light peach)
/* accent: pxSetAccent('orange'|'slate'|'steel'|'peach'|any palette colour as name or hex) BEFORE createDeck(). The accent replaces orange for subtitles, brand text,
   the cover subtitle and the series slot; the colour it displaces takes the accent's old slot (series swap, same rule as the HTML kit).
   PX.orange keeps meaning "the accent" so existing calls need no change. accInk = accent as text on white, accDark = accent as text on ink. */
const PX_ACCENTS={
  orange:{acc:'F15D22',ink:'F15D22',dark:'F15D22'},
  slate :{acc:'415057',ink:'415057',dark:'C1D1D3'},
  steel :{acc:'819095',ink:'415057',dark:'C1D1D3'},
  peach :{acc:'F9A477',ink:'C2400C',dark:'F9A477'}};
/* Any palette colour (name or hex): accInk = darkest-needed ramp colour that reads on white (>=4.5:1), accDark = colour that reads on ink (>=4.5:1 on 233038: the accent, else lighter ramp colours).
   Same ramp rule as Kit.setAccent in kit.js (family of the colour = its theme colour + 5 tints, light to dark). */
const PX_NAMES={orange:'F15D22',slate:'415057',steel:'819095',peach:'F9A477','light-blue':'E0F2F3',asphalt:'233038','grey-blue':'C1D1D3','light-peach':'FDD9C4'};
function pxDerive(hex){
  const H=s=>[0,2,4].map(i=>parseInt(s.slice(i,i+2),16)), T=t=>t.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('').toUpperCase();
  const hls=c=>{const[r,g,b]=H(c).map(v=>v/255),mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2;let h=0,s=0;if(mx!==mn){const d=mx-mn;s=l>.5?d/(2-mx-mn):d/(mx+mn);h=mx===r?((g-b)/d+(g<b?6:0)):mx===g?(b-r)/d+2:(r-g)/d+4;h/=6;}return[h,l,s];};
  const rgb=(h,l,s)=>{const f=(p,q,t)=>{t=(t+1)%1;return t<1/6?p+(q-p)*6*t:t<.5?q:t<2/3?p+(q-p)*(2/3-t)*6:p;};if(!s)return T([l*255,l*255,l*255]);const q=l<.5?l*(1+s):l+s-l*s,p=2*l-q;return T([f(p,q,h+1/3)*255,f(p,q,h)*255,f(p,q,h-1/3)*255]);};
  const lm=(c,m,o)=>{const[h,l,s]=hls(c);return rgb(h,Math.min(1,l*m+o),s);};
  const tints=c=>{if(c==='FFFFFF')return[.95,.85,.75,.65,.5].map(f=>T([255*f,255*f,255*f]));const l=hls(c)[1];
    if(l<.2)return[[.1,.9],[.25,.75],[.5,.5],[.75,.25],[.9,.1]].map(([m,o])=>lm(c,m,o));if(l>.8)return[.9,.75,.5,.25,.1].map(m=>lm(c,m,0));
    return[lm(c,.2,.8),lm(c,.4,.6),lm(c,.6,.4),lm(c,.75,0),lm(c,.5,0)];};
  const lin=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4);},L=c=>{const[r,g,b]=H(c).map(lin);return .2126*r+.7152*g+.0722*b;},ratio=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
  let c=String(hex||'orange').trim().replace(/^#/,'');c=(PX_NAMES[c.toLowerCase()]||c).toUpperCase();
  const th=['FFFFFF','233038','E0F2F3','1D1D1B','F15D22','F9A477','FDD9C4','415057','819095','C1D1D3'];
  const fam=th.find(f=>f===c||tints(f).includes(c))||th.filter(f=>f!=='FFFFFF').map(f=>[f,H(f).reduce((q,x,k)=>q+(x-H(c)[k])**2,0)]).sort((u,v)=>u[1]-v[1])[0][0];
  const ramp=[...new Set([fam,...tints(fam),c])].sort((u,v)=>L(v)-L(u)),i=ramp.indexOf(c);
  const ink=ramp.slice(i).find(x=>ratio(x,'FFFFFF')>=4.5)||ramp[ramp.length-1];
  const dark=ramp.slice(0,i+1).reverse().find(x=>ratio(x,'233038')>=4.5)||ramp[0];   // c, else lighter
  return{acc:c,ink,dark};}
/* pxSetAccent('orange'|'slate'|'steel'|'peach'|'light-blue'|...|'#RRGGBB'): the four classic names keep their hand-tuned values, any other palette colour is derived */
function pxSetAccent(name){
  const a=PX_ACCENTS[name]||pxDerive(name);
  const base=['415057','F15D22','C1D1D3','F9A477','819095','233038','FDD9C4'];   // default order
  const ser=base.slice(); const old=ser.indexOf(a.acc);
  if(a.acc!=='F15D22'){ if(old>=0) ser[old]='F15D22'; else ser[6]='F15D22'; ser[1]=a.acc; }   // accent takes slot 2, orange goes where the accent was (slot 7 when it was in none)
  PX_SERIES.length=0; ser.forEach(c=>PX_SERIES.push(c));
  PX.orange=a.acc; PX.accInk=a.ink; PX.accDark=a.dark; return a; }
/* ---- OPCO logos and cover pattern in the accent (e.g. a "Scope by OPCO" slide) ---- */
/* The dot pattern of the cover is orange; with another accent it is repainted in that colour. */
function pptRecolorPattern(dataUrl, hex) {
  if (!dataUrl || hex === 'F15D22') return Promise.resolve(dataUrl);
  return new Promise((res) => { const im = new Image(); im.onload = () => { try { const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight; const g = c.getContext('2d'); g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#' + hex; g.fillRect(0, 0, c.width, c.height); res(c.toDataURL('image/png')); } catch (e) { res(dataUrl); } }; im.onerror = () => res(dataUrl); im.src = dataUrl; });
}
/* OPCO logos of the IAG Transform template, rasterised (PNG, 4x) so every PowerPoint shows them. key -> { data, w, h } with w/h the aspect. */
async function pptOpcoPngs(logos) {  // logos = { key: [w, h, base64 svg] } (Kit has them; assets/template/opco_logos/*.svg)
  const out = {};
  await Promise.all(Object.keys(logos).map((k) => new Promise((res) => {
    const [w, h, b64] = logos[k], im = new Image();
    im.onload = () => { try { const sc = 5, c = document.createElement('canvas'); c.width = Math.round(w * sc); c.height = Math.round(h * sc); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); out[k] = { data: c.toDataURL('image/png'), w, h }; } catch (e) {} res(); };
    im.onerror = () => res(); im.src = 'data:image/svg+xml;base64,' + b64;
  })));
  return out;
}
/* name -> key (case, spaces and signs ignored): ba baw britishairways · ib ibe iberia · ibx ibs i2 iberiaexpress · vy vlg vueling · ei ein aerlingus · lv level · cargo iagcargo · loyalty iagloyalty · iag */
const pptOpcoKey = (name) => ({ ba: 'ba', baw: 'ba', britishairways: 'ba', ib: 'ib', ibe: 'ib', iberia: 'ib', ibx: 'ibx', ibs: 'ibx', iberiaexpress: 'ibx', ibexpress: 'ibx', i2: 'ibx', vy: 'vy', vlg: 'vy', vueling: 'vy', ei: 'ei', ein: 'ei', aerlingus: 'ei', lv: 'lv', level: 'lv', iagcargo: 'cargo', cargo: 'cargo', iagloyalty: 'loyalty', loyalty: 'loyalty', iag: 'iag' })[String(name || '').toLowerCase().replace(/[^a-z0-9]/g, '')];
/* Draws OPCO logos in a row (an OPCO with no logo in the template is written by name) inside a box; returns nothing. */
function pptOpcoRow(slide, OL, names, x, y, w, h) {
  const items = names.map((n) => { const L = OL[pptOpcoKey(n)]; return L ? { L, n, w: h * L.w / L.h } : { n, w: Math.max(0.5, String(n).length * 0.075) }; });
  const gap = 0.14, tot = items.reduce((a, i) => a + i.w, 0) + gap * Math.max(0, items.length - 1), k = Math.min(1, w / tot);
  let cx = x;
  items.forEach((i) => { const iw = i.w * k, ih = h * k; if (i.L) slide.addImage({ data: i.L.data, x: cx, y: y + (h - ih) / 2, w: iw, h: ih, altText: i.n }); else slide.addText(String(i.n), { x: cx, y, w: iw, h, fontFace: 'Arial', fontSize: 8, bold: true, color: PX.ink, margin: 0, valign: 'middle' }); cx += iw + gap * k; });
}

/* MRO supplier logos (PNG already, no rasterising): bundle = { logos:{key:[w,h,b64 png]}, aliases:{alias:key} } from `python scripts/mro_logos.py json "Name,..." out.json`.
   pptMroLogos(bundle) -> { key: {data,w,h} } (same shape as pptOpcoPngs, so pptOpcoRow draws them: pass pptMroKey in place of the OPCO key). */
function pptMroLogos(bundle) { const o = {}; Object.keys(bundle.logos).forEach((k) => { const [w, h, b] = bundle.logos[k]; o[k] = { data: 'data:image/png;base64,' + b, w, h }; }); return o; }
const pptMroKey = (bundle, name) => bundle.aliases[String(name || '').toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]/g, '')];
/* Row of MRO supplier logos (a supplier with no logo is written by name). */
function pptMroRow(slide, bundle, names, x, y, w, h) { const ML = pptMroLogos(bundle); const OL = {}; const ns = names.map((n, i) => { const k = pptMroKey(bundle, n); if (k) OL['k' + i] = ML[k]; return n; }); pptOpcoRowKeyed(slide, OL, ns, x, y, w, h); }
function pptOpcoRowKeyed(slide, OL, names, x, y, w, h) { const items = names.map((n, i) => { const L = OL['k' + i]; return L ? { L, n, w: h * L.w / L.h } : { n, w: Math.max(0.5, String(n).length * 0.075) }; }); const gap = 0.18, tot = items.reduce((a, i) => a + i.w, 0) + gap * Math.max(0, items.length - 1), k = Math.min(1, w / tot); let cx = x; items.forEach((i) => { const iw = i.w * k, ih = h * k; if (i.L) slide.addImage({ data: i.L.data, x: cx, y: y + (h - ih) / 2, w: iw, h: ih, altText: i.n }); else slide.addText(String(i.n), { x: cx, y, w: iw, h, fontFace: 'Arial', fontSize: 8, bold: true, color: PX.ink, margin: 0, valign: 'middle' }); cx += iw + gap * k; }); }

const PW=10, PH=5.625, PM=0.45;

/* number helpers: values in millions with 2 decimals, true minus, en dash for blanks/zero */
const pxM=v=>v==null||!isFinite(v)?'–':(v<0&&Math.abs(v)>=5000?'−':'')+(Math.abs(v)/1e6).toFixed(2);
const pxM0=v=>v==null||!isFinite(v)||Math.abs(v)<5000?'–':pxM(v);
const pxD=v=>v==null||!isFinite(v)?'–':(Math.abs(v)<5000?'0.00':(v>0?'+':'−')+(Math.abs(v)/1e6).toFixed(2));
const pxP=(v,b)=>b?((v-b)/b>=0?'+':'−')+(Math.abs((v-b)/b)*100).toFixed(1)+'%':'';
const pxPages=(arr,n)=>{ const o=[]; for(let i=0;i<arr.length;i+=n) o.push(arr.slice(i,i+n)); return o.length?o:[[]]; };
const pxNice=max=>{ const steps=[1,2,5,10,20,25,50,100,200,250,500,1000]; const s=steps.find(x=>max/x<=6)||2000; return {step:s,max:Math.ceil(max/s)*s}; };
const pxZebra=i=>i%2?PX.tealL:PX.white;

function createDeck(PptxGenJS,ASSETS,opts={}){
  const pptx=new PptxGenJS(); pptx.layout='LAYOUT_16x9'; pptx.author=opts.author||'IAG Transform'; pptx.title=opts.title||'Results';
  let count=0; const foot=opts.footer||'';
  const CONF='INTERNAL USE ONLY  │  NOT FOR ONWARD DISTRIBUTION';
  pptx.defineSlideMaster({title:'IAG_COVER',background:{color:PX.ink},objects:[
    {image:{data:ASSETS.pattern,x:7.35,y:0,w:2.65,h:PH}},
    {image:{data:ASSETS.logoNeg,x:PM,y:4.98,w:2.0,h:2.0*106/782}},
    {text:{text:CONF,options:{x:3.2,y:5.2,w:4.8,h:0.25,fontFace:'Arial',fontSize:7.5,color:PX.lgrey,align:'center'}}}]});
  pptx.defineSlideMaster({title:'IAG_CONTENT',background:{color:PX.white},objects:[
    {image:{data:ASSETS.icon,x:9.38,y:0.27,w:0.2,h:0.2*274/182}},
    {text:{text:'IAG Transform',options:{x:PM,y:5.3,w:1.6,h:0.22,fontFace:'Arial',fontSize:7.5,bold:true,color:PX.accInk}}},
    {text:{text:CONF,options:{x:3.0,y:5.3,w:4.8,h:0.22,fontFace:'Arial',fontSize:7.5,color:PX.ink,align:'center'}}}],
    slideNumber:{x:9.2,y:5.3,w:0.4,h:0.22,fontFace:'Arial',fontSize:7.5,color:PX.grey,align:'right'}});
  const HDR=(t,o={})=>({text:t,options:Object.assign({bold:true,color:PX.white,fill:{color:PX.ink},fontFace:'Arial',fontSize:7.5,valign:'middle',align:'left'},o)});
  const CEL=(t,o={})=>({text:String(t==null?'':t),options:Object.assign({color:PX.ink,fontFace:'Arial',fontSize:7.5,valign:'middle',align:'left'},o)});
  const GRP=(t,span)=>[{text:t,options:{colspan:span,bold:true,color:PX.ink,fill:{color:PX.teal},fontFace:'Arial',fontSize:7,align:'left'}}];
  const deck={pptx,HDR,CEL,GRP,
    get slideCount(){ return count; },
    cover({title,fleet,date,line}){ const s=pptx.addSlide({masterName:'IAG_COVER'}); count++;
      s.addText(title,{x:PM,y:1.1,w:6.6,h:1.5,fontFace:'Arial',fontSize:32,bold:true,color:PX.white,margin:0,valign:'top'});
      if(fleet) s.addText(fleet,{x:PM,y:2.95,w:6.4,h:0.4,fontFace:'Arial',fontSize:16,bold:true,color:PX.accDark,margin:0});
      s.addText(date||new Date().toLocaleDateString('en-GB',{month:'long',year:'numeric'}),{x:PM,y:3.4,w:6,h:0.3,fontFace:'Arial',fontSize:12,color:PX.white,margin:0});
      if(line) s.addText(line,{x:PM,y:3.75,w:6,h:0.3,fontFace:'Arial',fontSize:10,color:PX.lgrey,margin:0});
      return s; },
    content(section,title,sub,src){ const s=pptx.addSlide({masterName:'IAG_CONTENT'}); count++;
      s.addText([{text:section,options:{bold:true}},{text:'  │  ',options:{color:PX.grey}},{text:title,options:{bold:true}}],{x:PM,y:0.2,w:8.8,h:0.42,fontFace:'Arial',fontSize:20,color:PX.ink,margin:0,valign:'middle',fit:'shrink'});
      if(sub) s.addText(sub,{x:PM,y:0.63,w:9.0,h:0.48,fontFace:'Arial',fontSize:11,color:PX.accInk,margin:0,valign:'top',fit:'shrink'});
      s.addText(src||foot,{x:PM,y:5.08,w:9.1,h:0.2,fontFace:'Arial',fontSize:6.5,color:PX.grey,margin:0,valign:'middle'});
      return s; },
    table(slide,rows,o){ return slide.addTable(rows,Object.assign({x:PM,w:9.1,fontFace:'Arial',fontSize:7.5,border:{type:'solid',pt:0.5,color:PX.lgrey},valign:'middle',margin:[0.02,0.06,0.02,0.06],autoPage:false},o)); },

    /* Stacked columns (one per category) with rows of text/pills aligned under each bar and a total above it.
       o = {categories:[names], series:[{name,color,values:[millions per category]}], totals:[numbers in millions],
            rows:[{label, cells:[string | {text,fill,color,bold}] }], unit:'EUR m', x:0.45, y:1.5, w:9.1, h:1.95, labelW:1.4}
       Method: manual plot-area layout (fractions) + hidden category axis + fixed axis scale, so bar centres and heights can be computed. */
    stackedWithRows(slide,o){
      const n=o.categories.length, cx=o.x??PM, cy=o.y??1.5, cw=o.w??9.1, ch=o.h??1.95, labW=o.labelW??1.4;
      const plotX=labW/cw, plotW=(cw-labW-0.05)/cw, ly=0.04, lh=0.92;
      const pos=o.categories.map((_,i)=>o.series.reduce((a,s)=>a+Math.max(0,s.values[i]),0)), neg=o.categories.map((_,i)=>o.series.reduce((a,s)=>a+Math.min(0,s.values[i]),0));
      const nice=pxNice(Math.max(...pos)*1.12), axMax=nice.max, axMin=Math.min(0,Math.floor(Math.min(...neg)/nice.step)*nice.step);
      slide.addChart(pptx.charts.BAR,o.series.map(s=>({name:s.name,labels:o.categories,values:s.values.map(v=>+v.toFixed(4))})),{x:cx,y:cy,w:cw,h:ch,barDir:'col',barGrouping:'stacked',chartColors:o.series.map(s=>s.color),catAxisHidden:true,
        valAxisMinVal:axMin,valAxisMaxVal:axMax,valAxisMajorUnit:nice.step,valAxisLabelFontSize:8,valAxisLabelFontFace:'Arial',valAxisLabelColor:PX.grey,valAxisLabelFormatCode:'0',valAxisLineShow:false,
        valGridLine:{color:PX.teal,size:0.75},catGridLine:{style:'none'},showLegend:false,barGapWidthPct:70,layout:{x:plotX,y:ly,w:plotW,h:lh}});
      const slot=cw*plotW/n, x0=cx+cw*plotX, pTop=cy+ch*ly, pH=ch*lh, yv=v=>pTop+pH*(1-(v-axMin)/(axMax-axMin));
      slide.addText(o.unit||'',{x:cx,y:cy,w:0.9,h:0.2,fontFace:'Arial',fontSize:7.5,color:PX.grey,margin:0});
      let lx=cx; o.series.forEach(s=>{ const w=0.1+s.name.length*0.05; slide.addShape(pptx.shapes.RECTANGLE,{x:lx,y:cy-0.2,w:0.09,h:0.09,fill:{color:s.color},line:{color:s.color,width:0}}); slide.addText(s.name,{x:lx+0.12,y:cy-0.255,w:w+0.1,h:0.2,fontFace:'Arial',fontSize:7,color:PX.ink,margin:0}); lx+=w+0.1; });
      (o.totals||pos).forEach((t,i)=>slide.addText(typeof t==='number'?t.toFixed(2):String(t),{x:x0+i*slot,y:yv(pos[i])-0.2,w:slot,h:0.18,fontFace:'Arial',fontSize:8.5,bold:true,color:PX.ink,align:'center',margin:0}));
      const rows=[{label:'',cells:o.categories.map(c=>({text:c,bold:true}))}].concat(o.rows||[]); const ry0=cy+ch+0.04, rh=0.255;
      rows.forEach((r,k)=>{ const y=ry0+k*rh;
        if(k>0) slide.addShape(pptx.shapes.RECTANGLE,{x:cx,y,w:cw,h:rh-0.02,fill:{color:k%2?PX.tealL:PX.white},line:{color:PX.white,width:0}});
        slide.addText(r.label,{x:cx+0.02,y,w:labW-0.05,h:rh-0.02,fontFace:'Arial',fontSize:7.5,bold:true,color:PX.ink,margin:0,valign:'middle'});
        r.cells.forEach((c,i)=>{ const cell=typeof c==='object'?c:{text:c}, w=slot-0.08, xc=x0+(i+0.5)*slot;
          slide.addText(cell.text,Object.assign({x:xc-w/2,y,w,h:rh-0.02,fontFace:'Arial',fontSize:k===0?7.5:7,bold:k===0,color:PX.ink,align:'center',valign:'middle',margin:0,fit:'shrink'},cell.fill?{fill:{color:cell.fill}}:{},cell.color?{color:cell.color}:{},cell.bold?{bold:true}:{})); }); });
      return {slot,x0,yv}; },

    lineChart(slide,o){ return slide.addChart(pptx.charts.LINE,o.series.map(s=>({name:s.name,labels:o.categories,values:s.values})),{x:PM,y:1.2,w:9.1,h:3.8,chartColors:o.series.map((s,i)=>s.color||PX_SERIES[i%PX_SERIES.length]),lineSize:2.25,lineDataSymbol:'circle',lineDataSymbolSize:5,
      showLegend:true,legendPos:'b',legendFontSize:8,legendFontFace:'Arial',legendColor:PX.ink,catAxisLabelFontSize:8,catAxisLabelColor:PX.grey,valAxisLabelFontSize:8,valAxisLabelColor:PX.grey,valAxisLabelFormatCode:'0.0',
      valGridLine:{color:PX.teal,size:0.75},catGridLine:{style:'none'},showValAxisTitle:!!o.unit,valAxisTitle:o.unit||'',valAxisTitleFontSize:8,valAxisTitleColor:PX.grey}); },
    stackedBars(slide,o){ return slide.addChart(pptx.charts.BAR,o.series.map(s=>({name:s.name,labels:o.categories,values:s.values})),{x:PM,y:1.2,w:9.1,h:3.8,barDir:'col',barGrouping:'stacked',chartColors:o.series.map(s=>s.color),showLegend:true,legendPos:'b',legendFontSize:8,legendFontFace:'Arial',legendColor:PX.ink,
      catAxisLabelFontSize:8,catAxisLabelColor:PX.grey,valAxisLabelFontSize:8,valAxisLabelColor:PX.grey,valAxisLabelFormatCode:'0.0',valGridLine:{color:PX.teal,size:0.75},catGridLine:{style:'none'},barGapWidthPct:50,showValAxisTitle:!!o.unit,valAxisTitle:o.unit||'',valAxisTitleFontSize:8,valAxisTitleColor:PX.grey}); }
  };
  return deck;
}
if(typeof module!=='undefined') module.exports={createDeck,PX,PX_SERIES,pxM,pxM0,pxD,pxP,pxPages,pxNice,pxZebra};
