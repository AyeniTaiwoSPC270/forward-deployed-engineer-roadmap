# Testing what happens at the same time

> Concurrency bugs are the ones that pass in CI, pass in staging, and corrupt data in production once a month. They are testable, but only if you stop testing single-threaded behaviour and start testing interleavings.

## Why ordinary tests miss races

A unit test runs one path through the code. A race requires two paths to interleave at a particular point, and the window is often nanoseconds wide. Your test executes the interleaving that happens to occur, once.

So the bug exists in the code, does not exist in the test, and appears in production under load — which is when the timing changes.

The response is not "test harder". It is to change the design so the race is either impossible or cheap to provoke.

## Four categories

**Data races**: two threads access a shared variable, at least one writes, without synchronisation. In Python the GIL hides many of these; in Go, Java and Rust they are the common failure.

**Lost updates**: read-modify-write without a lock or an atomic operation. Two requests read balance 100, both add 10, both write 110.

**Deadlocks**: two locks acquired in inconsistent order. Thread A holds X and wants Y; thread B holds Y and wants X.

**Ordering assumptions**: code assumes a message arrives before another, or that a callback fires before the next line runs.

## Provoking a race deterministically

The most valuable technique: **make the interleaving explicit** by injecting a barrier or a hook at the critical point.

```python
import threading

class Barrier:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
    def wait(self):
        self.entered.set()
        self.release.wait(timeout=5)

def test_lost_update_is_prevented(account, barrier):
    def deposit(n):
        for _ in range(n):
            account.deposit(1)
            barrier.wait()   # force both threads into the window
    threads = [threading.Thread(target=deposit, args=(50,)) for _ in range(2)]
    for t in threads: t.start()
    barrier.release.set()
    for t in threads: t.join()
    assert account.balance == 100
```

If the implementation is correct, the test passes. If it uses a non-atomic read-modify-write, the barrier forces the interleaving where the update is lost, and the test fails reliably rather than once a month.

## Stress testing, with a purpose

Run many threads for many iterations and check an invariant. It is probabilistic, but it is the only way to find races you cannot reason about.

```python
def test_counter_invariant():
    counter = Counter()
    def work():
        for _ in range(1000):
            counter.increment()
    threads = [threading.Thread(target=work) for _ in range(16)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert counter.value == 16_000
```

Rules that make stress tests useful:

- **Assert an invariant that must hold**, not a specific interleaving.
- **Run long enough** — thousands of iterations, not ten.
- **Increase contention**: more threads than cores, tight loops, no sleeps.
- **Keep it out of the PR suite** if it takes minutes; run it nightly and on changes to the concurrent code.
- **Seed any randomness** so a failure can be replayed.

## Databases and distributed systems

The races that matter most are across processes, and a lock in application memory does not help.

**Concurrent writes**: two transactions updating the same row. Test the lost update directly — open two connections, read in both, write in both, assert the final state (which will reveal whether you have optimistic locking).

**Unique constraints under concurrency**: two requests creating the same user. Test that one succeeds and one gets a clean conflict, not a 500.

**Idempotency**: send the same request twice with the same idempotency key and assert one effect. Then send it concurrently from two threads.

**Out-of-order delivery**: deliver messages 2, 1, 3 to a consumer and assert the final state is correct. This is where "last write wins" quietly loses data.

```python
def test_idempotent_charge(payments, charge_request):
    a = payments.charge(charge_request, key="k1")
    b = payments.charge(charge_request, key="k1")
    assert a.id == b.id
    assert payments.count_for("k1") == 1
```

## Deadlock detection

A deadlock test hangs, which in CI becomes a timeout with no information. Two defences.

**Timeouts everywhere.** Every lock acquisition, every wait, has a timeout. A deadlock then becomes a failure with a stack trace instead of a hung job.

**Lock ordering.** Assign each lock a number and acquire in ascending order, always. This makes deadlock impossible by construction, and it is easier to enforce than to test.

To catch violations, a debug build can record the lock order and assert it. That is a test that runs in development and catches the ordering error before it becomes a production hang.

## What to test versus what to design away

Testable concurrency is designed concurrency. In order of preference:

1. **Remove the shared state.** Per-request state, immutable data, message passing.
2. **Use a primitive with the guarantee you need.** An atomic counter, a database transaction with the right isolation, a queue with a single consumer per partition.
3. **Test the primitive's use**, not the primitive. Assert that the critical section is entered once, that the lock is held across the whole read-modify-write.
4. **Stress test** as a backstop, nightly.

The order matters: a codebase that relies on stress tests to catch races has races in it.

## A checklist for reviewing concurrent code

- Is every shared mutable value protected by the same lock everywhere it is touched?
- Is the read and the write in the same critical section, or is there a gap?
- Are locks always acquired in the same order?
- Does every wait have a timeout?
- Is the operation idempotent if it is retried?
- Is there a test that provokes the interleaving, not just one that runs it once?

That list, applied in review, prevents more concurrency bugs than any suite.

:::practice "Provoke a race"
1. Write a counter with a non-atomic increment. Run 16 threads × 1,000 and observe the wrong total.
2. Add a barrier at the critical point and show the failure becomes deterministic.
3. Fix it with a lock, then with an atomic primitive. Compare the failure modes under stress.
4. Write a lost-update test against a database using two connections.
5. Send the same idempotent request twice concurrently; assert one effect.
6. Add lock-order assertions in a debug build and try to violate them.
:::

:::resources
WATCH | Testing what happens at the same time — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+testing+happens+same+time | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Concurrent code has a test that forces the dangerous interleaving, not just one that runs it.
- Every lock and wait has a timeout, and locks are acquired in a documented order.
- Idempotency is tested under concurrent duplicate requests, not just sequential ones.
:::
