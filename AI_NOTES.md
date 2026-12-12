# AI collaboration notes

## Candidate decision

Codex suggested Part C so a recording could follow an order handoff into a support tool. The candidate selected the product storefront (Part A) and explained, “I wanted to show how two products share one template.” The same renderer now loads Classic and Hazelnut from separate JSON files.

## Three errors found in the first routing implementation

Codex ran these additional probes before the 15-question benchmark. They are engineering checks performed by the AI during this session. The candidate can repeat them and review the behavior before presenting it.

1. **“Can I track how much caffeine I drink?”** The first order rule matched the word “track” anywhere and routed a caffeine question to order support. The probe printed a positive order match. The revised rule ties “track” to a shipment, parcel, order, tracking number or link.
2. **“My order arrived broken.”** The first order rule treated “arrived” alone as evidence of a missing shipment. The probe returned the order-status route. The fixed rule requires an indication of non-arrival or delay. A damage route uses the broken-bottle policy and asks for a photo and order number.
3. **“My parcel never arrived.”** The first rule missed this phrasing and retrieval ranked the health policy first. The updated non-arrival rule covers both “parcel” and “order” with explicit negative wording. The regression check now returns the order handoff with zero model tokens.

See `test_routing.py` for repeatable checks. The 15-question grade is a separate assessment of the generated answers.
