# Escalation (sample policy)

A high-risk shipment of a high-importance product needs a high-priority ticket. Any other high-risk shipment (low or medium importance) needs a medium-priority ticket. Medium and low risk shipments need no ticket.

Procedure: first read the shipment record, then estimate the delay risk, then choose the priority from the rules above, and propose the ticket with a short reason. A human must approve it before it is saved.

Example: probability 0.85 with medium importance gives a medium-priority ticket. Probability 0.85 with high importance gives a high-priority ticket. Probability 0.55 gives no ticket, whatever the importance.

If the person rejects the ticket, do not propose it again in the same request.
