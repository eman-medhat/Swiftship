"""Compare chunk sizes and k: how often is the right document retrieved?"""
from rag import build_store

QUESTIONS = {
    "What compensation is given for a late delivery?": "compensation.md",
    "Which shipments need a high priority ticket?": "escalation.md",
    "What probability counts as high risk?": "risk_levels.md",
    "When should we tell the customer about a delay?": "customer_notification.md",
    "Can we change the shipping mode after dispatch?": "shipping_modes.md",
    "What checks do heavy parcels need?": "heavy_parcels.md",
    "Can I use the customer's gender?": "data_privacy.md",
    "What must every ticket contain?": "ticket_rules.md",
    "What happens when a customer calls many times?": "customer_care.md",
    "What should operations do during discount campaigns?": "discount_campaigns.md",
    "Which warehouse blocks exist?": "warehouses.md",
    "Can I type internal data into a public search engine?": "employee_guidelines.md",
}

for size, overlap in [(250, 40), (500, 80), (1000, 150)]:
    store = build_store(size, overlap, name=f"eval_{size}")
    for k in (1, 3, 5):
        found = sum(any(d.metadata["source"] == src for d in store.similarity_search(q, k=k))
                    for q, src in QUESTIONS.items())
        print(f"chunk={size} overlap={overlap} k={k}: {found}/{len(QUESTIONS)}")
