-- FDE-220 Lab 2 — reference answers.

-- name: q1_open_titles
select title
from tickets
where status = 'open'
order by priority desc, id asc;

-- name: q2_unassigned
select id, title
from tickets
where assignee_id is null
order by id;

-- name: q3_may
select id
from tickets
where opened_at >= '2026-05-01T00:00:00Z'
  and opened_at < '2026-06-01T00:00:00Z'
order by opened_at desc, id desc;

-- name: q4_printer
select id, title
from tickets
where lower(title) like '%printer%'
order by id;

-- name: q5_bucket
select id,
       case status
           when 'open' then 'active'
           when 'waiting' then 'pending'
           else 'done'
       end as bucket
from tickets
order by id;

-- name: q6_counts
select count(*)                    as total,
       count(assignee_id)          as assigned,
       count(*) - count(assignee_id) as unassigned
from tickets;

-- name: q7_top
select id
from tickets
where priority = 3
order by opened_at desc, id desc
limit 3;
