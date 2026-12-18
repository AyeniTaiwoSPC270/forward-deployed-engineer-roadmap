# The interview bank

68 questions, grouped by the area they test. Each has what the interviewer is really checking,
and the shape of an answer that scores. The shape is not a script: fill it with your own
project, your own failure, your own number.

Practise out loud, timed. Reading an answer is not practice. Use `tools/make_calendar.py` and
the Term 6 `FDE-630` weeks to schedule two mock loops; record them and watch yourself.

## A. The screen — you and the role (6)

**1. What does a forward deployed engineer do?**
*Testing:* whether you understand the job is not "engineer who travels".
*Skeleton:* builds in the client's environment, under the client's constraints; owns the last
mile from working software to working for them; writes the handover. Say which part you have
actually done and which you have only read about.

**2. Why this company, and why this role?**
*Testing:* whether you will still be there in a year.
*Skeleton:* one specific thing they ship, one specific thing you built that touches it, one thing
you want to learn there that you cannot learn alone.

**3. Tell me about yourself in two minutes.**
*Testing:* structure and relevance.
*Skeleton:* what you did before (15 s), what you decided and why (15 s), what you have built since
(60 s, with a URL), what you want next (15 s). No childhood, no hobby unless it is relevant.

**4. You have no professional engineering experience. Why should we hire you?**
*Testing:* honesty and evidence.
*Skeleton:* concede it. Then point at the evidence: five projects used by strangers, a restore
drill with a time, a client's written reference. Say what you will need support with in month one.

**5. What do you want to be doing in three years?**
*Testing:* whether your plan fits the role's path.
*Skeleton:* a direction, not a title: solutions you own end to end for a set of clients. Name the
skill you are building toward it.

**6. What are you weak at?**
*Testing:* whether you can name a real weakness without dressing it up.
*Skeleton:* one technical gap with a plan and a date, one working-habit weakness with a change you
made. Never "I work too hard".

## B. Coding (10)

**7. Reverse a linked list, then do it without extra memory.**
*Testing:* pointer discipline, thinking aloud.
*Skeleton:* restate, ask about empty and single node, write it, walk through with a three-node list.

**8. Find the first non-repeating character in a string.**
*Testing:* whether you reach for the right data structure.
*Skeleton:* one pass with a count map, one pass to find the first count of one. Say the complexity
before you are asked.

**9. Given a list of intervals, merge the overlaps.**
*Testing:* sorting, edge cases, clarity.
*Skeleton:* sort by start, one pass comparing to the last kept interval, handle touching edges
explicitly, say what happens with identical intervals.

**10. Implement an LRU cache.**
*Testing:* whether you know why two structures are needed.
*Skeleton:* hash map plus doubly linked list, or a language built-in only if you can say what it
does internally. Name the trade-off.

**11. Write a function that parses this CSV safely. Where does it break?**
*Testing:* whether you test your own code without being asked.
*Skeleton:* quoting, embedded newlines, BOM, a ragged row, a huge file. Write two tests before the
parser.

**12. This function is slow. Make it faster.**
*Testing:* measurement before optimisation.
*Skeleton:* measure, find the hotspot, fix that, measure again. If you say "use a cache" without
measuring, you fail the question.

**13. Design the API for this small feature.**
*Testing:* whether you think about callers and failure.
*Skeleton:* one endpoint, the request and response with an example, the error codes and what they
mean, what is idempotent, what happens on retry.

**14. Here is code you did not write. What is wrong with it?**
*Testing:* reading skill and manners.
*Skeleton:* start with what it does, then the risk order: correctness, then security, then
readability. Never start with style.

**15. How do you test this?**
*Testing:* whether you know the difference between a unit and an integration test.
*Skeleton:* the behaviour that matters, the boundary cases, what you will fake and what you will
not, and the one test that must fail if the main path breaks.

**16. Live debugging: this returns the wrong number.**
*Testing:* method under observation.
*Skeleton:* reproduce, narrow with a print or a breakpoint, form one hypothesis at a time, say what
you expect before you run it. Narrate; silence reads as guessing.

## C. Systems and Linux (8)

**17. A process uses 100% CPU and the box is slow. What do you do?**
*Testing:* whether you have actually done it.
*Skeleton:* `top` to find the process, `ps` for the arguments, `strace` or a profiler to see what
it is doing, then decide: kill, throttle, or fix. Say what you would check before killing.

**18. Disk is full. Walk me through it.**
*Testing:* order of operations.
*Skeleton:* which mount, what is large, deleted-but-open files, logs, then the fix and the
prevention (rotation, retention, an alert at 80%).

**19. What happens when you type a URL and press enter?**
*Testing:* whether your model of the stack is connected.
*Skeleton:* resolver, TCP, TLS, request, server, response, render. Pick one layer and go deep; say
where you would look for a slow page.

**20. What is a file descriptor, and what does "too many open files" mean?**
*Testing:* whether you can connect a limit to a symptom.
*Skeleton:* what it is, the ulimit, how it leaks in code (a socket not closed on an error path),
how you find the leak.

**21. Explain permissions, and why 644 and 755 are common.**
*Testing:* basics, but also whether you understand least privilege.
*Skeleton:* owner/group/other, read/write/execute, the octal arithmetic, then what you would do
differently for a secret file.

**22. What is a systemd unit, and what would you put in a service unit?**
*Testing:* whether you can run something reliably.
*Skeleton:* exec, user, restart policy, dependencies, environment file, logs to journal. Say what
you would not put in it.

**23. How do you find out why a service failed to start at 3 am?**
*Testing:* evidence-first thinking.
*Skeleton:* journal for the unit, exit code, environment, then the code path. Say what you would
record for next time.

**24. What is in your runbook for a web service that is down?**
*Testing:* whether you have written one.
*Skeleton:* check from outside, check the process, check dependencies, check recent changes, then
roll back before you fix forward. Name the rollback command.

## D. Networking (6)

**25. Two hosts cannot reach each other. How do you find out where it stops?**
*Testing:* layered method.
*Skeleton:* interface and route, then ping, then port with `nc` or `curl`, then name resolution,
then firewall on both sides, then the application log. Say what each result rules out.

**26. Explain TCP versus UDP and when you would choose each.**
*Testing:* whether the choice is grounded.
*Skeleton:* reliability and ordering versus latency and overhead; examples; what happens to your
choice on a lossy mobile network.

**27. What is a private network range, and why does it matter in a client deployment?**
*Testing:* whether you have hit the collision problem.
*Skeleton:* RFC 1918 ranges, collisions with the client's network, and the design you would pick to
avoid one.

**28. Walk me through a TLS handshake and one way it fails.**
*Testing:* whether "it is HTTPS" is the end of your model.
*Skeleton:* certificate exchange, verification, key agreement; failure cases: expired cert, wrong
hostname, missing intermediate, clock skew.

**29. What does a load balancer need to know about your service?**
*Testing:* health checks and timeouts.
*Skeleton:* a health endpoint that tests a dependency, sensible timeouts, connection draining, and
what happens to in-flight requests during a deploy.

**30. How would you give a client's service network access to one internal API and nothing else?**
*Testing:* least privilege in network form.
*Skeleton:* private subnet, route, security group or network policy referencing the API's address,
egress default deny, and how you prove it (a test that the other ports fail).

## E. Cloud and containers (8)

**31. What belongs in a container image, and what does not?**
*Testing:* whether you understand images as build artefacts.
*Skeleton:* application and dependencies; not secrets, not config, not data, not build tools.
Mention the base image choice and the size.

**32. Why is my image 1.2 GB?**
*Testing:* practical experience.
*Skeleton:* layer history, cached package lists, build tools in the runtime layer, a fat base;
the fix: multi-stage build, slim base, `.dockerignore`.

**33. Explain the difference between a container and a virtual machine.**
*Testing:* whether the model is real.
*Skeleton:* shared kernel, namespaces and cgroups, isolation vs security boundary, why that
difference matters for a client's compliance.

**34. What does a CI pipeline for this repository need to do?**
*Testing:* whether you have shipped.
*Skeleton:* lint, test, build, scan, deploy to staging, a manual gate for production, a rollback
path, and the time budget. Say what you would leave out at first.

**35. How do you keep secrets out of the pipeline and the repository?**
*Testing:* security hygiene.
*Skeleton:* secret store, injected at runtime, per-environment, rotated, never in logs; a scanner in
CI that fails the build.

**36. What is the difference between a container restart and a redeploy, and when does each fail?**
*Testing:* operations depth.
*Skeleton:* restart keeps the image and config; redeploy changes them; a crash loop needs the logs,
not a restart.

**37. What are your first four alerts for a new service?**
*Testing:* whether alerts have consequences.
*Skeleton:* error rate, latency, saturation, and one business-level signal; each with a threshold,
a consequence, and a first action. No alert without a runbook.

**38. What is infrastructure as code for, beyond saving typing?**
*Testing:* whether you know the real benefit.
*Skeleton:* reviewable change, reproducible environment, drift detection, and the disaster case:
rebuild from the repository.

## F. Data and AI (8)

**39. Design a pipeline that turns this raw export into a daily number.**
*Testing:* whether you think about failure and reruns.
*Skeleton:* source, staging, transform, quality gate, publish; idempotent rerun; freshness bound;
who is the consumer.

**40. This dashboard number is wrong. How do you find out why?**
*Testing:* lineage thinking.
*Skeleton:* definition, then source table, then the transformation, then the input; check the row
count and the null rate at each step. Say the check you would add afterwards.

**41. When would you not use an LLM?**
*Testing:* engineering judgement over enthusiasm.
*Skeleton:* when the answer must be exact and auditable, when a lookup or a rule does it, when
latency or cost is the constraint, when you cannot evaluate it.

**42. How do you evaluate a retrieval system?**
*Testing:* whether "it seems good" is your standard.
*Skeleton:* a labelled set of questions with the right source, recall at k, precision, and a check
on whether the answer is grounded in the retrieved text.

**43. What causes hallucination, and what would you do about it?**
*Testing:* mechanism, not folklore.
*Skeleton:* the model completing plausibly without grounding; fix with retrieval, citations,
constrained output, a refusal path, and a check on unsupported claims.

**44. How would you cut the cost of this AI feature in half?**
*Testing:* measurement.
*Skeleton:* measure tokens and calls per request, then cache, shrink context, use a smaller model
where the eval allows, batch, and re-run the eval to prove quality held.

**45. What is data quality, in operational terms?**
*Testing:* whether you can make it concrete.
*Skeleton:* tests on the columns that matter, freshness, volume, distribution, and a gate that
stops publication. Plus who is told, and how.

**46. A client asks for personally identifiable data in a demo. What do you do?**
*Testing:* ethics and nerve.
*Skeleton:* say no, explain the rule, offer a synthetic or redacted set, and put the decision in
writing. Never "it is only a demo".

## G. Debugging and incidents (8)

**47. Tell me about your worst production incident.**
*Testing:* ownership and honesty.
*Skeleton:* timeline, what you saw, what you did, what you missed, the change that prevented it.
Use a real one, with a real consequence.

**48. You deployed and the error rate tripled. What now?**
*Testing:* rollback discipline.
*Skeleton:* roll back first, confirm recovery, then diagnose. Say the rollback command and how long
it takes, because you have timed it.

**49. A client says "it is slow" and gives you nothing else.**
*Testing:* how you convert a complaint into a measurement.
*Skeleton:* define slow against what, from where, at what time; measure; find the layer; report
with numbers.

**50. You cannot reproduce the bug. What do you do?**
*Testing:* method when evidence is thin.
*Skeleton:* get the request id, the timestamp, the input; add logging; reproduce from the log;
never guess-fix.

**51. How do you decide whether to fix forward or roll back?**
*Testing:* risk judgement.
*Skeleton:* by blast radius and time to a safe state, not by pride. Fix forward only when the fix is
smaller and safer than the rollback.

**52. Write the postmortem for that incident.**
*Testing:* whether you can be blameless in practice.
*Skeleton:* impact, timeline, cause, contributing factors, detection gap, actions with owners and
dates. No names as causes.

**53. How do you know your monitoring is working?**
*Testing:* whether you test the alarm.
*Skeleton:* you have fired each alert on purpose, and each has been followed by someone who was not
there when it was written.

**54. Something breaks at 2 am and you are on call. Walk me through the first ten minutes.**
*Testing:* whether you have a routine.
*Skeleton:* acknowledge, assess impact from the dashboard, check recent changes, mitigate, then
communicate to the client with a time for the next update.

## H. Client-facing (8)

**55. Explain what you built to someone who has never used a terminal.**
*Testing:* translation without condescension.
*Skeleton:* the job it does, the time it saves, what they must do, what happens when it fails. No
technology names unless they help.

**56. The client wants a feature that will not work. How do you say no?**
*Testing:* nerve plus an alternative.
*Skeleton:* agree on the outcome they want, explain the constraint with evidence, offer two options
with costs, let them choose. Never a bare no.

**57. You are two weeks behind. Tell the client.**
*Testing:* bad news early.
*Skeleton:* what is done, what slipped, why, what changes, two options with dates. Say it before
they notice.

**58. The client asks for their data in a spreadsheet by Friday. Your design cannot do that yet.**
*Testing:* whether you bend the design or the promise.
*Skeleton:* deliver the outcome by the date with the smallest change (a manual export), and put the
permanent change in the plan with a date.

**59. How do you scope work you have never done?**
*Testing:* honesty about uncertainty.
*Skeleton:* a discovery step with a fixed price, then a range: known, unknown, and the decision
point. Never a single confident number for an unknown.

**60. How do you hand over a system you built?**
*Testing:* whether you have done it.
*Skeleton:* the six artefacts — map, access, runbooks, dependency inventory, known issues, next
three tasks — plus a recorded walkthrough where they type and you keep quiet.

**61. The client's security team wants a review of your work. What do you bring?**
*Testing:* whether you can survive scrutiny.
*Skeleton:* the identity model, the data flows, where secrets live, the dependency inventory, and
the list of what you know is still weak.

**62. Why should the client trust you with their production system?**
*Testing:* the whole role in one question.
*Skeleton:* because you have done it before, with evidence: a restore time, a rollback time, a
runbook someone else used, a client who wrote a reference.

## I. Behavioural (6)

**63. Tell me about a time you missed a deadline.**
**64. Tell me about a time you disagreed with a colleague.**
**65. Tell me about something you learned quickly and used immediately.**
**66. Tell me about a mistake that cost someone time or money.**
**67. Tell me about a time you asked for help.**
**68. Tell me what you are working on right now, outside work.**

*For 63–68:* answer from `STORIES.md`, in 90 seconds, with a number in the last sentence. If you
have no story yet, say when you will have one — then write it that week.

## How to practise

| When | What | Time |
|---|---|---|
| weekly from week 20 | 3 questions, out loud, recorded, watched back | 30 min |
| weekly from week 85 | 1 coding question on a timer, then explain it | 45 min |
| week 100 and 115 | a full mock loop: screen, coding, systems, client, behavioural | 2 h |
| week 118–122 | 2 per day from the weak sections only | 30 min |

Score yourself each time: did I answer the question asked, did I give a number, did I stop talking
when I was done. Those three fix most failed interviews.
