/* ---- number display for inputs: 1.132.200,00 · extra decimals are hidden, never rounded ---- */
function fmtMoney(v){
  if(v==null||v==='') return '';
  if(typeof v!=='number'||!isFinite(v)) return String(v);
  const neg=v<0; const s=Math.abs(v).toFixed(8); let [i,d]=s.split('.'); d=d.slice(0,2);
  i=i.replace(/\B(?=(\d{3})+(?!\d))/g,'.');
  return (neg&&(+i.replace(/\./g,'')>0||+d>0)?'-':'')+i+','+d;
}
const rawNum=v=>v==null?'':(typeof v==='number'?String(v).replace('.',','):String(v));
function parseNumTxt(t){
  t=String(t).trim().replace(/\s/g,''); if(t==='') return null;
  let u=t;
  if(u.includes(',')) u=u.replace(/\./g,'').replace(',','.');
  else if(/^-?\d{1,3}(\.\d{3})+$/.test(u)) u=u.replace(/\./g,'');
  const n=Number(u); return isFinite(n)?n:t;
}
