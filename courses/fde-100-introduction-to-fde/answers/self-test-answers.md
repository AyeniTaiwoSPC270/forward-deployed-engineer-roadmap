# Self-test answers

Answer aloud first. If your answer matches the sense of these, move on; if it is vaguer, reread
the chapter named in brackets.

## The job

1. Listen, build, deploy, teach. Teaching is skipped most often, because the engineer leaves
   before adoption is proven. *(Ch. 1)*
2. It invites a feature list instead of a workflow, and features are how you build the wrong
   thing confidently. *(Ch. 1)*
3. An FDE writes the production code in the customer's environment; a solutions architect
   designs and sells, usually without owning the implementation. *(Ch. 1)*
4. Who does this today and how long does it take; what happens if it is wrong; who owns it
   when I leave. *(Ch. 2)*
5. Because a crash triggers investigation, while a plausible wrong number is copied into a
   decision and may never be questioned. *(Ch. 2, Ch. 11)*
6. Running where the customer works, used by them, with a named owner after you leave.
   *(Ch. 1)*
7. Because an LLM demo is easy and making it work on a specific customer's messy documents is
   not; the last mile is the product. *(Ch. 1)*
8. CV screen, recruiter call, technical screen, take-home/live build, customer or design
   round. The customer round eliminates most self-taught candidates. *(Ch. 3)*
9. The gradual addition of unscoped work. "We can — it's two days. Do you want it instead of
   X, or after it?" *(Ch. 3, Ch. 11)*
10. The person who does the work daily, not necessarily the person who signs the invoice.
    *(Ch. 2)*

## The machine

11. Processor, memory, disk. Disk is slowest. *(Ch. 4)*
12. Because RAM holds everything live, and the heavy labs (Docker, clusters, databases) want
    more than that at once. *(Ch. 4)*
13. A file is bytes with a name on disk; a process is a program loaded into memory and running,
    with a PID and resources. *(Ch. 4)*
14. Success. Non-zero means failure, which is how scripts and CI decide what to do next.
    *(Ch. 4)*
15. stderr. Mixing errors into stdout makes logs unsearchable and can corrupt piped output.
    *(Ch. 4)*
16. An absolute path starts at the root and works from anywhere; a relative path starts at
    your current folder. *(Ch. 4)*
17. Because the list lives in memory, and the file is larger than available RAM, so the system
    swaps to disk and the machine stalls. *(Ch. 4)*
18. Schedules processes, enforces permissions, manages memory and devices, and provides the
    file system. *(Ch. 4)*
19. An interpreter executes source directly (Python); a compiler translates it into another
    form before running (C, Go). *(Ch. 4, Ch. 6)*
20. Binary floating point cannot represent most decimals exactly, so totals drift; use integer
    minor units or `Decimal`. *(Ch. 4, Ch. 6)*

## The network

21. Turns a hostname into an IP address; failure looks like "server not found", not a slow
    page. *(Ch. 5)*
22. A number identifying a service on a machine; HTTPS uses 443. *(Ch. 5)*
23. It proves the server's identity and encrypts the channel. It does not prove the site is
    trustworthy or the code safe. *(Ch. 5)*
24. DNS, TCP, TLS, HTTP, render. *(Ch. 5)*
25. 401 = not authenticated; 403 = authenticated but not permitted. *(Ch. 5)*
26. A proxy or load balancer reached nothing valid behind it: the backend is down, crashed, or
    not listening. *(Ch. 5)*
27. A 404 means the server answered and has no such resource; a DNS failure means the request
    never reached a server at all. *(Ch. 5)*
28. `localhost` means "this machine"; the phone asks itself. *(Ch. 5)*
29. The environment differs: versions, variables, paths, services running locally but not
    deployed. *(Ch. 5)*
30. The application (or the data request), not the network. *(Ch. 5)*

## Code

31. Syntax, runtime, logic. Logic has no message. *(Ch. 6)*
32. Bottom line first (exception), then the file and line, then the calls above it. *(Ch. 6)*
33. An integer and a string; `42 + 1` works, `"42" + 1` raises `TypeError`. *(Ch. 6)*
34. Runs `main()` only when the file is executed, not when it is imported (for example by a
    test). *(Ch. 7)*
35. It reads by column name, so a reordered or extra column does not silently shift values.
    *(Ch. 7)*
36. The check-then-create dance for a missing key. *(Ch. 7)*
37. Bad input is expected; raising turns a data problem into a crash and loses the rest of the
    report. *(Ch. 7)*
38. To give each project its own package versions so projects cannot break each other.
    *(Ch. 10)*
39. It fails when the behaviour is wrong — it asserts on a value, not on the fact that the code
    ran. *(Ch. 7, Ch. 9)*
40. So the same data produces the same report every run; unstable ordering looks like a bug to
    the reader. *(Ch. 7)*

## Working

41. The steps to operate and recover the system, written for someone who did not build it.
    *(Ch. 2, Ch. 12)*
42. Staging is the rehearsal environment; production is what customers use. *(Ch. 3)*
43. So secrets and environment-specific settings stay out of the code and out of Git.
    *(Ch. 5, Ch. 10)*
44. To learn what actually happened and prevent repetition; blameless because blame hides
    information. *(Ch. 2)*
45. Runs the tests (and often the build and deploy checks) automatically. *(Ch. 3, Ch. 4)*
46. How much breaks when the thing fails. *(Ch. 2, Ch. 12)*
47. Twenty minutes of your own effort, then ask a four-part question. *(Ch. 8)*
48. Watch once without typing; rebuild from memory; change one thing; explain in five
    sentences. *(Ch. 12)*
49. Start at the next lab, not at week one. *(Ch. 12)*
50. What changed for the person using it. *(Ch. 1, Ch. 9)*
