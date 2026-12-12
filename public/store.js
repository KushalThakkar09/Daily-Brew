const $ = s => document.querySelector(s);
const money = n => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(n).replace(/\.00$/,"");
async function read(name) {
  const r = await fetch("/data/" + encodeURIComponent(name) + ".json");
  if (!r.ok) throw Error("Cannot load the coffee shelf.");
  return r.json();
}
const escape = value => String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let products, catalog, promo, product;
let counts = {};
try { counts = JSON.parse(localStorage.getItem("daily-brew-bag") || "{}") || {}; } catch {}
function count(slug) { return Number.isSafeInteger(counts[slug]) && counts[slug] > 0 ? counts[slug] : 0; }
const active = () => Date.now() >= Date.parse(promo.start) && Date.now() < Date.parse(promo.end);
function promoUpdate() {
  $("#offer").hidden = !active();
  $("#offer").textContent = promo.message + " · " + promo.code;
  if ($("#bag").open) renderBag();
}
function persist() {
  try {localStorage.setItem("daily-brew-bag", JSON.stringify(counts));} catch {}
  $("#bagbtn").textContent = "Bag ("+products.reduce((n,p)=>n+count(p.slug),0)+")";
}
function renderBag() {
  const items = products.filter(p=>count(p.slug));
  const subtotal = items.reduce((n,p)=>n+p.price*count(p.slug),0);
  const qty = items.reduce((n,p)=>n+count(p.slug),0);
  const discount = active() && qty >= promo.minPacks ? subtotal*promo.percent/100 : 0;
  $("#bagbody").innerHTML = items.length ? items.map(p=>`<div class="line"><div><b>${escape(p.title)}</b><small>${count(p.slug)} × ${money(p.price)}</small></div><button data-remove="${escape(p.slug)}">Remove one</button></div>`).join("") + (discount ? `<p>${escape(promo.code)} applied · −${money(discount)}</p>` : "") + `<div class="line"><b>Merchandise total</b><b>${money(subtotal-discount)}</b></div><small>Demo bag · no payment collected</small>` : "<p>Your bag is empty.</p>";
}
function render() {
  const p=product, rating=p.reviews.reduce((s,r)=>s+r.stars,0)/p.reviews.length;
  document.title=p.brand+" · "+p.title;
  $("#shop").innerHTML=`<div class="crumb"><span>Shop</span> / <span>${escape(p.category)}</span> / ${escape(p.title)}</div>
  <section class="product"><figure><img src="${escape(p.image)}" alt="${escape(p.alt)}"><figcaption>${escape(p.notes)}</figcaption></figure>
  <div class="product-copy"><p class="eyebrow">${escape(p.pack)}</p><h1>${escape(p.title)}</h1><a class="rating" href="#reviews"><span aria-hidden="true">★</span> ${rating.toFixed(1)} · ${p.reviews.length} reviews</a><p class="lead">${escape(p.description)}</p>
  <div class="price"><strong>${money(p.price)}</strong> <del>${money(p.mrp)}</del><small>Save ${money(p.mrp-p.price)}</small></div>
  <div class="flavours"><span>Flavour</span><div>${catalog.map(c=>`<a class="pill" ${c.slug===p.slug?'aria-current="true"':''} href="?product=${encodeURIComponent(c.slug)}">${escape(c.label)}</a>`).join("")}</div></div>
  <button class="add" id="add">Add six-pack to bag <span>→</span></button>
  <ul class="benefits">${p.benefits.map(b=>`<li>${escape(b)}</li>`).join("")}</ul></div></section>
  <section class="details"><div><h2>Inside the bottle</h2><h3>Ingredients</h3><p>${escape(p.ingredients)}</p><h3>How to serve</h3><p>${escape(p.serve)}</p></div><div><h2>Good to know</h2>${p.faqs.map(([q,a])=>`<details><summary>${escape(q)}</summary><p>${escape(a)}</p></details>`).join("")}</div></section>
  <section id="reviews"><h2>From the coffee shelf</h2><div class="review-grid">${p.reviews.map(r=>`<article><span aria-label="${r.stars} out of 5 stars">${"★".repeat(r.stars)}</span><blockquote>${escape(r.text)}</blockquote><b>${escape(r.name)}</b></article>`).join("")}</div></section>`;
  $("#add").onclick=()=>{counts[p.slug]=count(p.slug)+1;persist();renderBag();$("#bag").showModal();};
}
try {
  [catalog,promo]=await Promise.all([read("catalog"),read("offer")]);
  products=await Promise.all(catalog.map(c=>read(c.slug)));
  product=products.find(p=>p.slug===new URLSearchParams(location.search).get("product")) || products[0];
  render();promoUpdate();persist();setInterval(promoUpdate,1000);
  $("#bagbtn").onclick=()=>{renderBag();$("#bag").showModal();};
  $(".close").onclick=()=>$("#bag").close();
  $("#bagbody").onclick=e=>{const slug=e.target.dataset.remove;if(slug){counts[slug]=Math.max(0,count(slug)-1);persist();renderBag();}};
} catch {$("#shop").textContent="The coffee shelf could not load. Refresh to try again.";}
