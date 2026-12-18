-- FDE-220 Lab 3 — reference answers.

-- name: q1_ticket_customer
select t.id, t.title, c.name as customer_name
from tickets t
join customers c on c.id = t.customer_id
order by t.id;

-- name: q2_no_tickets
select c.name
from customers c
where not exists (select 1 from tickets t where t.customer_id = c.id)
order by c.name;

-- name: q3_message_counts
select t.id,
       coalesce(c.n, 0) as comments,
       coalesce(a.n, 0) as attachments
from tickets t
left join (select ticket_id, count(*) as n from comments    group by ticket_id) c
       on c.ticket_id = t.id
left join (select ticket_id, count(*) as n from attachments group by ticket_id) a
       on a.ticket_id = t.id
order by t.id;

-- name: q4_no_comments
select t.id
from tickets t
where not exists (select 1 from comments c where c.ticket_id = t.id)
order by t.id;

-- name: q5_employee_manager
select e.name as employee, m.name as manager
from employees e
left join employees m on m.id = e.manager_id
order by e.name;

-- name: q6_customer_open
select c.name as customer_name, t.id as ticket_id
from customers c
left join tickets t on t.customer_id = c.id and t.status = 'open'
order by c.name, t.id;

-- name: q7_join_vs_where
select c.name as customer_name, t.id as ticket_id
from customers c
join tickets t on t.customer_id = c.id
where t.status = 'open'
order by c.name, t.id;
