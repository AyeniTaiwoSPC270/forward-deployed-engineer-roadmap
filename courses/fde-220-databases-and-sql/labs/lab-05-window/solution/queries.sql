-- FDE-220 Lab 5 — reference answers.

-- name: q1_latest_event
select ticket_id, status, changed_at
from (
    select ticket_id, status, changed_at,
           row_number() over (
               partition by ticket_id
               order by changed_at desc, id desc
           ) as rn
    from ticket_events
) ranked
where rn = 1
order by ticket_id;

-- name: q2_running_total
select day,
       amount_cents,
       sum(amount_cents) over (order by day) as running_total
from daily_revenue
order by day;

-- name: q3_ranks
select name, score,
       row_number() over (order by score desc, name) as rn,
       rank()       over (order by score desc) as rnk,
       dense_rank() over (order by score desc) as dense
from players
order by score desc, name;

-- name: q4_delta
select day,
       amount_cents,
       amount_cents - lag(amount_cents) over (order by day) as change
from daily_revenue
order by day;

-- name: q5_priority_share
select priority,
       count(*) as n,
       round(100.0 * count(*) / sum(count(*)) over (), 1) as pct
from tickets
group by priority
order by priority;

-- name: q6_top_two
select customer_id, id, priority
from (
    select customer_id, id, priority,
           row_number() over (
               partition by customer_id
               order by priority desc, id asc
           ) as rn
    from tickets
) ranked
where rn <= 2
order by customer_id, rn;
