/* ===== Generic "inject inputs into the original Excel model" kit (JSZip, no spreadsheet library needed) =====
   Idea: keep the original .xlsx untouched (formulas, styles, validations, comments, calc sheets) and rewrite only the
   input cells that differ from the original. Excel recalculates everything when the file is opened.

   You provide:
     - the original workbook as base64 (MODEL_B64)
     - edits: { 'Sheet name': Map('row,col' -> value | null | {f:'formula'}) }   (null clears the cell)
   Use:
     const {zip, skipped} = await injectIntoWorkbook(JSZip, MODEL_B64, edits);
     const blob = await zip.generateAsync({type:'blob', compression:'DEFLATE',
       mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});
   Build `edits` by diffing a function inputCells(state) -> Map('Sheet|row,col' -> value) for the current state against the
   same function applied to the state parsed from the original workbook (only differences are written).
*/

const xe=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const colNum=ref=>{ const m=ref.match(/^([A-Z]+)/)[1]; let n=0; for(const ch of m) n=n*26+ch.charCodeAt(0)-64; return n; };
const colName=n=>{ let s=''; while(n>0){ const m=(n-1)%26; s=String.fromCharCode(65+m)+s; n=Math.floor((n-1)/26); } return s; };

/* edits: Map "r,c" -> value | null | {f:'formula'} ; returns {xml, skipped:[refs]} */
function editSheetXml(xml,edits){
  const skipped=[];
  const i0=xml.indexOf('<sheetData>'), i1=xml.indexOf('</sheetData>');
  if(i0<0||i1<0) return {xml,skipped:[...edits.keys()]};
  const head=xml.slice(0,i0+11), tail=xml.slice(i1), data=xml.slice(i0+11,i1);
  const rows=[]; const rre=/<row\b[^>]*?(?:\/>|>[\s\S]*?<\/row>)/g; let m;
  while((m=rre.exec(data))){ const t=m[0]; const rn=+t.match(/\br="(\d+)"/)[1]; const open=t.match(/^<row\b[^>]*?>/)[0].replace(/\/>$/,'>');
    const self=/\/>$/.test(t.match(/^<row\b[^>]*>/)[0]); const inner=self?'':t.slice(t.indexOf('>')+1,t.lastIndexOf('</row>'));
    const cells=[]; const cre=/<c\b[^>]*?(?:\/>|>[\s\S]*?<\/c>)/g; let cm; while((cm=cre.exec(inner))) cells.push({col:colNum(cm[0].match(/\br="([A-Z]+\d+)"/)[1]),xml:cm[0]});
    rows.push({r:rn,open,cells,dirty:false}); }
  const byRow=new Map(rows.map(r=>[r.r,r]));
  const styleOf=(rn,col)=>{ const me=byRow.get(rn); if(me){ const l=me.cells.filter(x=>x.col<col).sort((a,b)=>b.col-a.col)[0]; if(l){ const s=l.xml.match(/\bs="(\d+)"/); if(s) return s[1]; } } for(let k=rn-1;k>=Math.max(1,rn-3);k--){ const rr=byRow.get(k); if(rr){ const c=rr.cells.find(x=>x.col===col); if(c){ const s=c.xml.match(/\bs="(\d+)"/); if(s) return s[1]; } } } return null; };
  [...edits.entries()].forEach(([key,val])=>{
    const [rn,cn]=key.split(',').map(Number); let row=byRow.get(rn);
    if(!row){ row={r:rn,open:`<row r="${rn}">`,cells:[],dirty:true}; rows.push(row); byRow.set(rn,row); }
    let cell=row.cells.find(x=>x.col===cn); const ref=colName(cn)+rn;
    let style=null;
    if(cell){ const s=cell.xml.match(/^<c\b[^>]*?\bs="(\d+)"/); style=s?s[1]:null;
      if(/<f\b[^>]*\bref="/.test(cell.xml)){ skipped.push(ref); return; } }    // master of a shared formula: leave untouched
    else style=styleOf(rn,cn);
    const sa=style?` s="${style}"`:'';
    let nx;
    if(val===null||val===undefined) nx=`<c r="${ref}"${sa}/>`;
    else if(typeof val==='object'&&val.f) nx=`<c r="${ref}"${sa}><f>${xe(val.f)}</f></c>`;
    else if(typeof val==='number') nx=`<c r="${ref}"${sa}><v>${isFinite(val)?val:0}</v></c>`;
    else nx=`<c r="${ref}"${sa} t="inlineStr"><is><t xml:space="preserve">${xe(val)}</t></is></c>`;
    if(cell) cell.xml=nx; else row.cells.push({col:cn,xml:nx});
    row.dirty=true;
  });
  rows.sort((a,b)=>a.r-b.r);
  const out=rows.map(r=>{ r.cells.sort((a,b)=>a.col-b.col); let open=r.open; if(r.dirty) open=open.replace(/\sspans="[^"]*"/,'');
    return r.cells.length?`${open}${r.cells.map(c=>c.xml).join('')}</row>`:`${open.replace(/>$/,'/>')}`; }).join('');
  return {xml:head+out+tail,skipped};
}



function diffInputCells(cur,base){            // cur/base: Map('Sheet|row,col' -> value)  ->  { sheet: Map('row,col' -> value|null) }
  const out={}; const keys=new Set([...cur.keys(),...base.keys()]);
  keys.forEach(k=>{ const a=cur.has(k)?cur.get(k):null, b=base.has(k)?base.get(k):null; if(a===b) return;
    const p=k.indexOf('|'); const sh=k.slice(0,p), rc=k.slice(p+1); (out[sh]=out[sh]||new Map()).set(rc,a); });
  return out;
}

async function injectIntoWorkbook(JSZipLib,modelB64,edits,opts={}){
  const zip=await JSZipLib.loadAsync(modelB64,{base64:true});
  const wbx=await zip.file('xl/workbook.xml').async('string');
  const rel=await zip.file('xl/_rels/workbook.xml.rels').async('string');
  const un=s=>s.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"');
  const rid={}; (rel.match(/<Relationship\b[^>]*>/g)||[]).forEach(t=>{ rid[t.match(/\bId="([^"]+)"/)[1]]=t.match(/\bTarget="([^"]+)"/)[1]; });
  const paths={}; (wbx.match(/<sheet\b[^>]*>/g)||[]).forEach(t=>{ const n=un(t.match(/\bname="([^"]*)"/)[1]); const r=t.match(/\br:id="([^"]+)"/)[1]; paths[n]='xl/'+rid[r].replace(/^\//,'').replace(/^xl\//,''); });
  const skipped=[];
  for(const sh of Object.keys(edits)){
    const p=paths[sh]; if(!p||!zip.file(p)) throw new Error('Sheet not found in the model: '+sh);
    const r=editSheetXml(await zip.file(p).async('string'),edits[sh]); zip.file(p,r.xml); r.skipped.forEach(x=>skipped.push(sh+'!'+x));
  }
  // force a full recalculation when Excel opens the file and drop the stale calculation chain (avoids a repair prompt)
  zip.file('xl/workbook.xml',wbx.replace(/<calcPr\b([^>]*?)\/>/,(m,a)=>/fullCalcOnLoad/.test(a)?m:`<calcPr${a} fullCalcOnLoad="1"/>`));
  if(zip.file('xl/calcChain.xml')){
    zip.remove('xl/calcChain.xml');
    zip.file('[Content_Types].xml',(await zip.file('[Content_Types].xml').async('string')).replace(/<Override\b[^>]*calcChain[^>]*\/>/,''));
    zip.file('xl/_rels/workbook.xml.rels',rel.replace(/<Relationship\b[^>]*calcChain[^>]*\/>/,''));
  }
  return {zip,skipped};
}

/* Optional: append an extra worksheet (for example notes, assumptions log, change list). rows = array of arrays (strings/numbers). */
async function addWorksheet(zip,name,rows,colWidths=[]){
  const nums=Object.keys(zip.files).map(f=>(f.match(/^xl\/worksheets\/sheet(\d+)\.xml$/)||[])[1]).filter(Boolean).map(Number);
  const n=Math.max(0,...nums)+1, part=`xl/worksheets/sheet${n}.xml`, rid='rIdAdded'+n;
  const cell=(r,c,v)=>{ if(v===''||v==null) return ''; const ref=colName(c)+r; return typeof v==='number'?`<c r="${ref}"><v>${v}</v></c>`:`<c r="${ref}" t="inlineStr"><is><t xml:space="preserve">${xe(v)}</t></is></c>`; };
  const body=rows.map((r,i)=>`<row r="${i+1}">${r.map((v,j)=>cell(i+1,j+1,v)).join('')}</row>`).join('');
  const cols=colWidths.length?`<cols>${colWidths.map((w,i)=>`<col min="${i+1}" max="${i+1}" width="${w}" customWidth="1"/>`).join('')}</cols>`:'';
  zip.file(part,`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">${cols}<sheetData>${body}</sheetData></worksheet>`);
  zip.file('[Content_Types].xml',(await zip.file('[Content_Types].xml').async('string')).replace('</Types>',`<Override PartName="/${part}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>`));
  zip.file('xl/_rels/workbook.xml.rels',(await zip.file('xl/_rels/workbook.xml.rels').async('string')).replace('</Relationships>',`<Relationship Id="${rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${n}.xml"/></Relationships>`));
  let wb=await zip.file('xl/workbook.xml').async('string'); const ids=(wb.match(/sheetId="(\d+)"/g)||[]).map(x=>+x.match(/\d+/)[0]);
  zip.file('xl/workbook.xml',wb.replace('</sheets>',`<sheet name="${xe(name)}" sheetId="${Math.max(0,...ids)+1}" r:id="${rid}"/></sheets>`));
}

if(typeof module!=='undefined') module.exports={editSheetXml,diffInputCells,injectIntoWorkbook,addWorksheet,colName,colNum};
