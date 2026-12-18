-- FDE-220 Lab 6 — reference answer. Exactly three indexes.
-- Q_D (status alone) is deliberately not indexed.

create index ix_a on tickets(customer_id, status, created_at);
create index ix_b on tickets(assignee_id, status);
create index ix_c on tickets(created_at);
