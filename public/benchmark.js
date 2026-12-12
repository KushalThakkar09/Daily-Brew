const scores=document.querySelector("#scores"), select=document.querySelector("select"), trace=document.querySelector("#trace");
const el=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n;};
try {
  const res=await fetch("/api/results"), d=await res.json();
  if (!res.ok) throw Error(d.error);
  const wrap=el("div",""), t=el("table","");
  wrap.className="tablewrap";const head=t.createTHead().insertRow();
  for (const h of ["Version","Avg input","Avg output","Avg latency","Good answers","₹ / 1,000¹"]) head.append(el("th",h));
  for (const row of d.summary) {const tr=t.insertRow();for (const v of [row.version,row.input,row.output,row.latency+" s",row.good+" / 15",row.projected_inr]) tr.insertCell().textContent=v;}
  wrap.append(t);scores.append(wrap,el("p",d.method),el("small",d.cost_note));
  d.rows.forEach((r,i)=>select.add(new Option((i+1)+". "+r.question,String(i))));
  function render(){
    const r=d.rows[Number(select.value)];
    trace.replaceChildren(el("p","Rubric · "+r.expected));
    const grid=el("div","");grid.className="review-grid";
    for (const [key,label] of [["baseline","Baseline"],["optimized","Optimized"]]){
      const a=r[key], card=el("article","");card.append(el("h3",label+" · "+(a.good?"Good":"Miss")),el("p",a.answer),el("small",a.route+" · "+a.input_tokens+" in / "+a.output_tokens+" out · "+a.latency_s+" s"),el("p","Review · "+a.note));grid.append(card);
    }
    trace.append(grid);
  }
  select.onchange=render;render();
} catch(e){scores.textContent=e.message;select.disabled=true;}
