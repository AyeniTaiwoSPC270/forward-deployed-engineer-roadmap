# Glossary

> Every term you will meet in the next three months, in the sense this programme uses it. When a later course uses a word you half-know, come back here first.

## The role and the work

**Forward deployed engineer (FDE).** A software engineer who works inside the customer's
environment, on the customer's problem, and is measured on whether the problem moved.

**Engagement.** A bounded piece of customer work with a start, a scope and an end. Usually
weeks to months, not years.

**Discovery.** The phase where you learn how the work actually happens, before proposing
anything. Outputs a brief, not software.

**Scope.** What is inside the engagement and, more importantly, what is explicitly outside it.

**Scope creep.** The gradual, always-reasonable addition of work that was not scoped. Controlled
by trading scope for time, never by silently absorbing it.

**Stakeholder.** Anyone who can say no, or who will be affected by the change. The person who
signs the invoice is not always the person who decides whether the thing gets used.

**Runbook.** The written procedure for operating or recovering a system. If it exists only in
someone's head, it is not a runbook.

**SLA / SLO.** Service level agreement: a promise to a customer. Service level objective: an
internal target that keeps the promise achievable.

**Blast radius.** How much breaks when this thing fails. A design question, not an incident
question, though incidents reveal it.

## The machine

**Bit.** A 0 or a 1. **Byte.** Eight bits; roughly one character.

**RAM.** Memory that holds what is currently running. Fast, small, erased on power-off.

**Disk.** Storage that survives power-off. Slow compared with RAM, much larger.

**Process.** A program loaded into memory and running, with an ID, memory, open files and
streams.

**PID.** Process identifier — the number the operating system uses to refer to a process.

**Thread.** A unit of execution inside a process, sharing its memory. Concurrency without
isolation.

**Kernel.** The core of the operating system; it schedules processes and enforces permissions.

**Shell.** The program that reads your commands and runs them (`bash`, `zsh`, PowerShell).

**PATH.** The list of folders the shell searches for a command. "Command not found" is usually
a PATH problem.

**stdin / stdout / stderr.** Input, normal output, error output. The three standard streams
every process gets.

**Exit code.** A number a process returns when it ends: `0` success, non-zero failure.

**Encoding.** The rule that turns bytes into characters. UTF-8 is the one to use.

**Absolute path / relative path.** From the root, or from where you currently are.

## The network

**IP address.** A machine's address on a network. IPv4 looks like `93.184.216.34`.

**DNS.** The system that turns a name into an IP address. Failure looks like "server not
found", not like a slow site.

**Port.** A number that identifies a service on a machine. 443 for HTTPS, 80 for HTTP, 22 for
SSH, 5432 for PostgreSQL.

**TCP.** The protocol that delivers bytes in order over a connection, or fails loudly.

**TLS.** Encryption plus proof of identity for a connection. What the `s` in `https` means.

**Certificate.** The document a server presents to prove its identity; it has an issuer, a
validity period and a set of names it is valid for.

**HTTP.** The request/response protocol of the web: a verb, a path, headers, an optional body.

**Header.** Metadata on a request or response, e.g. `Content-Type: application/json`.

**Status code.** A three-digit answer. `2xx` worked, `3xx` look elsewhere, `4xx` your request,
`5xx` their server.

**401 / 403.** Not authenticated / authenticated but not allowed.

**404 / 500.** Not found / the server failed while handling a valid request.

**502 / 504.** A proxy got a bad response from the backend / got no response in time.

**CORS.** A browser rule about which origins may call an API. Not a server security control,
despite how it is often described.

**Proxy / reverse proxy.** A machine in the middle. A reverse proxy sits in front of servers
and forwards requests to them.

**CDN.** A cache close to the user, serving static files so the origin does not have to.

**latency / throughput.** How long one request takes / how many you can handle per second.

## Code and programs

**Source code.** Text a person wrote. **Program.** Something that can be executed.

**Interpreter.** A program that reads source and carries it out (Python). **Compiler.** A
program that translates source into another form before running (C, Go, Rust).

**Syntax error.** The text could not be parsed; nothing ran.

**Runtime error.** Valid text, impossible situation; an exception.

**Logic error.** Ran fine, wrong answer. No message. The dangerous one.

**Exception.** Python's name for a runtime error you can catch.

**Traceback.** The list of calls leading to an exception. Read it bottom-up.

**Function.** Named, reusable block with inputs and an output.

**Variable.** A name bound to a value.

**Type.** What kind of value something is: `int`, `str`, `float`, `list`, `dict`.

**Mutable / immutable.** Whether a value can change in place.

**Module / package.** A file of Python / a folder of modules with an `__init__.py`.

**Virtual environment.** A per-project set of installed packages, so projects cannot break each
other.

**Dependency.** A package your project needs. **Lock file.** The exact versions resolved, so
installs are reproducible.

**Test.** Code that asserts behaviour. **Unit test.** One small piece. **Integration test.**
Several pieces together. **End-to-end test.** Through the whole system.

**Fixture / mock.** Test setup data / a stand-in for something real.

**Refactor.** Change structure without changing behaviour. Requires tests.

**Technical debt.** A shortcut you took knowingly, with interest payable later.

## Working on a team

**Repository (repo).** A project folder tracked by Git.

**Commit.** A recorded snapshot with a message. **Branch.** A line of work. **Merge.** Combining
branches. **Pull request (PR).** A proposal to merge, reviewed by others.

**Main.** The branch that is deployed, by convention.

**CI (continuous integration).** A machine that runs tests on every push. **CD (delivery /
deployment).** Getting the result into an environment, automatically.

**Staging / production.** The rehearsal environment / the one customers use.

**Environment variable.** Configuration passed in from outside the code, so secrets are not
committed.

**Secret.** A password, key or token. Never in Git. Rotation is part of using one.

**Incident.** An unplanned event that degrades service for customers. **Postmortem.** The
written account afterwards, blameless by design.

**On-call.** Being the person responsible for responding to alerts.

## Data and AI (a preview)

**Schema.** The shape of stored data: tables, columns, types, constraints.

**Migration.** A versioned change to a schema.

**Index.** A structure that makes lookups fast at the cost of write speed and space.

**Query plan.** What the database intends to do, and usually why it is slow.

**ETL / ELT.** Extract, transform, load — in that order, or with the transform after loading
into the warehouse.

**Warehouse.** A database built for analysis rather than transactions.

**Data contract.** An agreement about the shape and meaning of data between producer and
consumer.

**Embedding.** A list of numbers representing meaning, used for search and clustering.

**RAG.** Retrieval-augmented generation: fetch relevant text, then ask a model to answer using
it.

**Evaluation (eval).** A test suite for model behaviour, with a score you can compare.

**Hallucination.** A confident, wrong answer from a model. Mitigated by grounding and evals,
never by asking the model to be careful.

**Token.** The unit models bill and process in; roughly three-quarters of a word.

## Where to go next

The glossary is deliberately short. FDE-105 and FDE-110 deepen the machine and the network;
FDE-120 starts the language properly; Term 4 covers operations vocabulary in full; Term 5
covers data and AI. When a word is missing here, that is a signal that the course which owns it
has not started yet.

:::resources
WATCH | Glossary — lecture (search: forward deployed engineer) | https://www.youtube.com/results?search_query=forward+deployed+engineer+glossary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
