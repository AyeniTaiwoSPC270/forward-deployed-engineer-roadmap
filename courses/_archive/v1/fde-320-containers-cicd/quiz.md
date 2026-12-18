# FDE-320 · Quiz & Exam

**Rules:** `Q1` 20 min closed book; `E1` 60 min, docs allowed, no AI. Key in `quiz-key.md`.

## `Q1` · Containers and pipelines · 10 pts · W61 Fri

10 questions · 1 pt each.

1. What invalidates the Docker build cache, and why does `COPY . .` before `pip install` ruin it?
2. What is the difference between an image and a container?
3. Volume vs bind mount — one line each, with the case where each is correct.
4. Why does a container exit immediately when its main process is a shell that returns?
5. Exit code 137 means what, and what are the two usual causes?
6. What does a `HEALTHCHECK` do that `depends_on` alone does not?
7. Why should a container run as a non-root user, and how do you prove it in CI?
8. Name three ways a secret leaks in a container pipeline.
9. Why is `latest` a bad tag for a deploy, and what should you use?
10. What does `depends_on: condition: service_healthy` guarantee — and what does it still not guarantee?

## `E1` · Exam · 15 pts · W62 Fri

60 minutes.

**Part A (8).** A Dockerfile has four faults: `FROM python:latest`, `COPY . .` before installing dependencies, `USER root`, and no `.dockerignore` (so `.git` and `node_modules` are copied). Fix all four and say what each fault cost.

**Part B (7).** A CI log shows a failing job. Diagnose: the actual error line, which step failed, whether it is a real test failure or infrastructure, and the one-line fix.
