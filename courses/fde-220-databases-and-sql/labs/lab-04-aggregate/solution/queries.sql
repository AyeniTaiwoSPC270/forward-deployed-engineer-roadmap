-- FDE-220 Lab 4 — reference answers.

-- name: q1_status_counts
select status, count(*) as n
from tickets
group by status
order by n desc, status;

-- name: q2_customer_coverage
select customer_id,
       count(*)                       as total,
       count(resolved_minutes)        as resolved,
       round(100.0 * count(resolved_minutes) / count(*), 1) as pct
from tickets
group by customer_id
order by customer_id;

-- name: q3_having
select c.name, count(*) as n
from tickets t
join customers c on c.id = t.customer_id
group by c.id, c.name
having count(*) >= 2
order by n desc, c.name;

-- name: q4_priority_split
select priority,
       sum(case when status = 'open'   then 1 else 0 end) as open_count,
       sum(case when status = 'closed' then 1 else 0 end) as closed_count
from tickets
group by priority
order by priority;

-- name: q5_averages
select avg(resolved_minutes)                                as avg_resolved,
       round(sum(resolved_minutes) * 1.0 / count(*), 2)      as avg_all
from tickets;

-- name: q6_event_span
select ticket_id,
       min(changed_at) as first_change,
       max(changed_at) as last_change,
       count(*)        as changes
from ticket_events
group by ticket_id
having count(*) > 1
order by ticket_id;

-- name: q7_share
select status,
       count(*) as n,
       round(100.0 * count(*) / sum(count(*)) over (), 1) as pct
from tickets
group by status
order by n desc, status;
