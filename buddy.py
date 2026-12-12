"""Keyword retrieval with IDF weights and deterministic sensitive-intent routes."""
import math
import re
import time
from collections import Counter
from decimal import Decimal
from baseline import ROOT, SYSTEM_PROMPT, call_llm, result

STOP = set("a an the of be does as on at so to in i or me my for after if is what how your can do with it our and per that are you much has about from which this is coffee brew daily cold bottle".split())
ALIASES = {"kholne":"opened", "baad":"after", "chalega":"storage", "din":"days", "keep":"storage",
           "fridge":"refrigerated", "opening":"opened", "ground":"grind", "shipping":"delivery",
           "basket":"baskets", "broken":"damaged", "dilute":"dilution", "bottled":"bottle",
           "ingredients":"ingredients", "cost":"costs", "sweetened":"sugar", "sugarfree":"sugar"}
UNKNOWN = "I’m not sure from our product guide. Our support team can help you check."
MEDICAL = re.compile(r"\b(pregnan\w*|heart|medicat\w*|doctor|disease|breastfeed\w*|diabet\w*|palpitations?|hypertension|blood pressure|nursing|safe for me)\b", re.I)
STATUS = re.compile(
    r"\b(?:where.{0,18}(?:order|parcel|package|shipment)|"
    r"track(?:ing)?\s+(?:(?:the|my|this|a)\s+)?(?:order|parcel|shipment|package|number|link)|"
    r"(?:order|parcel|package|shipment)\s+(?:status|tracking)|"
    r"(?:order|parcel|package|shipment)\b.{0,36}(?:hasn.t|has not|never|not|yet to)\s+(?:arrived?|come|been delivered)|"
    r"(?:order|parcel|package|shipment)\b.{0,20}\b(?:late|missing|delayed))\b", re.I)
DAMAGE = re.compile(r"\b(?:broken|shattered|damaged|leaking)\b", re.I)


def terms(text):
    words = (ALIASES.get(w,w) for w in re.findall(r"[a-z0-9]+", text.lower()))
    return {w for w in words if w not in STOP}


def load_index():
    rows = []
    counts = Counter()
    for p in sorted((ROOT / "kb").glob("*.txt")):
        body = p.read_text(encoding="utf-8")
        tokens = terms(body.split("topic: ",1)[1])
        counts.update(tokens)
        rows.append((p.stem, body, tokens))
    weights = {w: math.log(1 + (len(rows)+0.5)/(n+0.5)) for w,n in counts.items()}
    return rows, weights


ROWS, WEIGHTS = load_index()


def retrieve(question):
    query = terms(question)
    hits = [(sum(WEIGHTS[w] for w in query & words), key, body) for key,body,words in ROWS]
    return [(key, body) for score,key,body in sorted(hits, reverse=True)[:2] if score > 0]


def shipping_quote(question):
    if not re.search(r"\b(shipping|delivery)\b", question, re.I):
        return None
    amounts = re.findall(r"(?:₹|rs\.?\s*|inr\s*)\s*(\d[\d,]*(?:\.\d{1,2})?)(?![\d.])", question, re.I)
    if len(amounts) != 1 or not re.search(r"\b(basket|cart|subtotal)\b", question, re.I):
        return None
    policy = next(body for key,body,_ in ROWS if key == "kb-012")
    threshold = re.search(r"free on baskets of ₹(\d+)", policy).group(1)
    fee = re.search(r"delivery fee is ₹(\d+)", policy).group(1)
    subtotal = Decimal(amounts[0].replace(",", ""))
    if subtotal >= Decimal(threshold):
        return f"Your basket qualifies for free standard delivery. The threshold is ₹{threshold}."
    return f"Standard delivery is ₹{fee} for this basket. Delivery is free on baskets of ₹{threshold} or more."


def answer(question):
    start = time.perf_counter()
    def fixed(text, route, sources):
        return result(question, text, 0, 0, start, route, sources)

    if MEDICAL.search(question):
        return fixed("For a personal health question, please consult your doctor about drinking coffee. They can advise you based on your health and medication.", "Health referral", ["kb-003"])
    if DAMAGE.search(question) and re.search(r"\b(bottle|coffee|order|packag\w*|parcel|delivery)\b", question, re.I):
        return fixed("Please do not consume the contents. Contact support with your order number and a photo of the damaged packaging so they can help.", "Damage handoff", ["kb-013"])
    if STATUS.search(question):
        return fixed("I’m sorry you’re still waiting. Please share your order number with our support team so they can check the shipment for you.", "Order handoff", ["kb-004"])
    quote = shipping_quote(question)
    if quote:
        return fixed(quote, "Delivery fee calculation", ["kb-012"])
    hits = retrieve(question)
    if not hits:
        return fixed(UNKNOWN, "Outside the guide", [])
    context = "\n".join(body for _,body in hits)
    instruction = "Respond briefly and directly. For Hinglish, reply in simple Hinglish. Do not infer an origin, tracking event or personal health recommendation.\n"
    text, tin, tout = call_llm(instruction + SYSTEM_PROMPT.format(kb=context), question)
    return result(question, text, tin, tout, start, "Retrieved context", [key for key,_ in hits])
