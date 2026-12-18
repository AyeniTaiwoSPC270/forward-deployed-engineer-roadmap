# Concurrency: threads, processes, and async

> Every program you write will eventually wait for something that is not the CPU. Concurrency is how you wait for many things at once without lying to yourself about what the machine is doing.

## What concurrency is for

There are exactly two reasons to make a program do more than one thing at a time.

**Waiting.** A network call, a disk read, a database query. The CPU is idle; you would like to use that time for other work. Almost all business software is in this category.

**Computing.** A CPU-bound loop over a million rows. The CPU is busy; you would like more CPUs. This is a smaller category, and it is what data pipelines and image processing look like.

The distinction determines the tool, and choosing wrong is the most common concurrency mistake in Python.

| Tool | Best for | Cost | GIL-bound? |
|---|---|---|---|
| `threading` | waiting, many small I/O tasks | memory per thread, shared-state bugs | yes for pure Python CPU work |
| `asyncio` | waiting, thousands of connections | one event loop, `async` everywhere | yes, but it yields |
| `multiprocessing` | computing | process startup, memory copies, pickling | no |
| `concurrent.futures` | a uniform wrapper over the above | nothing extra | depends on executor |

## The GIL, in one paragraph

CPython has a global interpreter lock: only one thread executes Python bytecode at a time. Threads therefore give you concurrency for **I/O** — while one waits on a socket, another runs — but not parallelism for **CPU** work. A number-crunching loop split across four threads runs at roughly the speed of one, plus overhead. This is a property of the implementation, not of the language, and it is why `multiprocessing` exists. It also means that for the I/O-heavy work an FDE actually does, threads and async are both fine, and the choice is about style and scale rather than speed.

## Threads, and the bug they invite

```python
from concurrent.futures import ThreadPoolExecutor

def fetch(url):
    return requests.get(url, timeout=10).json()

with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(fetch, urls))
```

Eight requests in flight, results in order, exceptions raised when you iterate. This is the correct first tool for "I have 500 URLs and I want them faster". `max_workers` is a limit you choose deliberately: 500 threads against one server is not concurrency, it is an attack.

The bug threads invite is **shared mutable state**. Two threads incrementing the same counter lose updates, because `counter += 1` is read, add, write, and the scheduler can switch between them. The fix is a lock, or better, a design where threads do not share anything:

```python
from threading import Lock
lock = Lock()

with lock:
    counter += 1
```

Locks bring their own disease: deadlock, where thread A holds lock 1 and wants lock 2 while thread B holds 2 and wants 1. Both wait forever. The prevention is an ordering rule — always acquire locks in the same global order — or, more practically, keep shared state out of threads entirely and pass results back through a queue.

## Async: one thread, many waits

`asyncio` runs a single event loop. You mark functions that may wait with `async def`, and you `await` the waits. While one coroutine is suspended on a network call, the loop runs another.

```python
import asyncio, aiohttp

async def fetch(session, url):
    async with session.get(url, timeout=10) as r:
        return await r.json()

async def main(urls):
    async with aiohttp.ClientSession() as session:
        return await asyncio.gather(*(fetch(session, u) for u in urls))

results = asyncio.run(main(urls))
```

`asyncio.gather` runs them concurrently; `asyncio.as_completed` yields them as they finish; a `Semaphore` bounds how many are in flight. One loop can hold thousands of connections because each costs a small object rather than a thread stack.

The rule that trips everyone: **inside async code, one blocking call stops everything.** `time.sleep(5)` blocks the loop for five seconds; `requests.get` blocks it for the duration of the call. There is no second thread to save you. Use `asyncio.sleep`, an async HTTP client, an async database driver — or, when a library has no async version, push it to a thread with `await asyncio.to_thread(fn)`. That single function is the escape hatch that makes async usable with the Python ecosystem as it actually is.

Async is contagious: once a function is `async`, every caller must be, up to the entry point where you call `asyncio.run`. That is a real architectural cost, and the reason not to make everything async by default. Use it where you have many concurrent waits — a scraper, a gateway, a websocket server — and use threads where you have a handful.

## Processes: the only real parallelism

```python
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor() as pool:
    results = list(pool.map(expensive, chunks))
```

Each worker is a separate interpreter with its own GIL, so four processes use four cores. The costs: process startup (tens of milliseconds each), memory (each process imports your modules), and serialisation — arguments and return values are pickled, so huge dataframes cost real time to move, and objects like open sockets cannot be sent at all.

The practical pattern for CPU work: chunk the data, send chunks, return summaries rather than raw rows, and size the pool to the number of cores, not to 64.

## The three questions before choosing

1. **Am I waiting or computing?** Waiting: threads or async. Computing: processes.
2. **How many at once?** A handful: threads, simplest. Thousands: async. Bound either with a semaphore or a pool size.
3. **What is shared?** If the answer is "nothing", you will have an easy time. If it is "a counter, a cache, a connection", decide the ownership before writing the loop.

## The bugs that only appear under concurrency

Three, and they are worth recognising by shape.

**The race.** Output depends on timing. The test passes on your laptop and fails in CI. The fix is to remove the shared state or protect it; retrying the test is not a fix.

**The deadlock.** Everything stops, no CPU is used, and the process must be killed. Usually two locks acquired in different orders, or a thread pool where tasks wait on other tasks in the same pool. A pool of one worker whose task submits another task will deadlock forever.

**The leak.** A thread pool created per request, an async task never awaited, a session never closed. Memory climbs, file descriptors run out, and the error is `Too many open files` three days later.

None of these are caught by unit tests that call the function once, sequentially. They are caught by a test that runs the concurrent path, and by reading the code with the question "what if the scheduler switches here?"

## A realistic FDE task

You must enrich 2,000 customer records from three HTTP APIs, with a rate limit of 10 requests per second, and write the results to a database.

The shape: an async producer with a `Semaphore(10)` and a rate limiter, batched inserts, retries with jitter on 429 and 5xx, and a checkpoint file so a crash resumes rather than restarts. The CPU work is trivial; the whole problem is waiting politely and not losing progress.

If you wrote it with 2,000 threads, it would work on your laptop and get you blocked by the vendor. If you wrote it sequentially, it would take an hour and a half instead of four minutes. The difference between those outcomes is not talent; it is choosing the tool from the two reasons concurrency exists, and bounding it.

:::practice "Wait for a hundred things, three ways"
1. Write a script that fetches 50 URLs sequentially and time it.
2. Do the same with `ThreadPoolExecutor(max_workers=10)`. Compare, and write down the ratio.
3. Do the same with `asyncio` + `aiohttp`, bounded by a `Semaphore(10)`. Compare again.
4. Deliberately block the event loop with `time.sleep(1)` inside an async function and observe the total time collapse to sequential. Fix it with `asyncio.to_thread`.
5. Run a CPU-bound loop over 4 chunks with threads, then with processes. Explain the difference in one sentence.
6. Cause a deadlock with two locks in opposite order in two threads; then fix it with an ordering rule.
:::

:::resources
WATCH | Concurrency: threads, processes, and async — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+concurrency+threads+processes+async | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I choose threads, async or processes from the waiting/computing distinction.
- Every pool and semaphore has a bound I chose on purpose.
- I know that one blocking call inside async stops everything, and how to escape it.
:::
