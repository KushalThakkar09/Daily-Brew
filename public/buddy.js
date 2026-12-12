const q = document.querySelector("#q"), form = document.querySelector("form"), reply = document.querySelector("#reply");
for (const button of form.querySelectorAll("[type=button]")) button.onclick = () => {q.value=button.textContent;q.focus();};
form.onsubmit = async e => {
  e.preventDefault();
  if (!q.value.trim()) return;
  const submit = form.querySelector(".add");
  submit.disabled = true;
  reply.textContent = "Checking the coffee guide…";
  try {
    const res = await fetch("/api/ask", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q.value})});
    const data = await res.json();
    if (!res.ok) throw Error(data.error);
    const h=document.createElement("h2"), p=document.createElement("p"), meta=document.createElement("small");
    h.textContent="Brew Buddy";p.textContent=data.answer;
    meta.textContent=[data.route, data.sources.join(" + "), data.input_tokens+" input / "+data.output_tokens+" output tokens", data.latency_s+" s"].filter(Boolean).join(" · ");
    reply.replaceChildren(h,p,meta);
  } catch (error) { reply.textContent=error.message; }
  finally {submit.disabled=false;}
};
