# FDE-330 · Quizzes & Exam

**Rules:** 20 min each, closed book. `E1` 60 min. Key in `quiz-key.md`.

## `Q1` · Terraform · 10 pts · W66

8 questions (1.25 each).

1. What is Terraform state, and why can you not delete the state file?
2. What does `terraform plan` compare?
3. What is state locking for, and what happens without it?
4. `count` vs `for_each` — which handles a removed element better, and why?
5. What is drift, and how do you detect it?
6. Why should a module take variables rather than read the environment directly?
7. What does `terraform import` do, and what does it not do?
8. What is the risk of `terraform apply -auto-approve` in production?

## `Q2` · Observability · 10 pts · W66

8 questions (1.25 each).

1. Counter vs gauge vs histogram — one line each.
2. Why is mean latency a misleading metric?
3. What is a trace, and what is a span?
4. What is a correlation ID for, and where should it be generated?
5. Why alert on symptoms rather than causes? Give one of each.
6. What is high cardinality, and why does it hurt?
7. What are the three pillars, and what question does each answer?
8. What makes an SLO meaningful — name its three components?

## `E1` · Exam · 20 pts · W67 Fri

60 minutes. You are given a `terraform plan` output and a dashboard screenshot.

1. **(8)** Find the destructive change in the plan: which resource, what happens, and what the consequence is for production.
2. **(6)** Critique three panels: which answers no real question, and which is misleading (mean latency hiding the tail).
3. **(6)** Write one alert rule for the incident implied by the dashboard: metric, threshold, window, and what the on-call should do.
