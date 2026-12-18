# 5 · PID 1, signals and the shutdown nobody tested

> Half of all "we lost writes during a deploy" incidents are one missing line: the process never heard the signal asking it to stop.

## The shutdown sequence, precisely

When the platform stops a container:

1. It sends **SIGTERM** to **PID 1** in the container.
2. It waits for the **grace period** — 10 seconds by default in Docker, 30 in Kubernetes unless set.
3. If the process has not exited, it sends **SIGKILL**. No cleanup, no flush, no courtesy.

Everything that goes wrong in a deploy happens in that window. Whether the process hears the signal, and whether it can finish, decides if a request is completed or dropped.

```bash
docker stop --time 30 myapp         # longer grace for a slow shutdown
docker inspect myapp --format '{{.Config.StopSignal}} {{.Config.StopTimeout}}'
```

## Who is PID 1, and why it matters

PID 1 is special in Linux: the kernel ignores default signal handling for it, so an unhandled SIGTERM is *dropped*. Your process must install a handler, or the platform's polite request becomes a hard kill.

Two ways this goes wrong:

**Shell form.** `CMD python app.py` runs `/bin/sh -c "python app.py"`. PID 1 is the shell. The shell does not forward SIGTERM to its child in most implementations. Python never hears it, runs to the grace period, then dies with SIGKILL.

**A start script that `exec`s nothing.** A `start.sh` that runs `python app.py` without `exec` makes the shell PID 1 for the same reason. Add `exec` and the shell is replaced by the process:

```bash
#!/bin/sh
set -eu
exec python -m app
```

## A correct handler, in three languages

**Python (FastAPI/uvicorn catches SIGTERM and drains by default; a custom server must do it):**

```python
import signal, sys, threading

stop = threading.Event()

def handle(signum, frame):
    print(f"signal {signum}: draining", flush=True)
    stop.set()

signal.signal(signal.SIGTERM, handle)
signal.signal(signal.SIGINT, handle)

# in the request loop: stop accepting new work, finish in-flight, then exit
```

**Node:**

```js
process.on('SIGTERM', () => {
  server.close(() => { console.log('drained'); process.exit(0); });
  setTimeout(() => process.exit(1), 25000).unref();   // never outlive the grace period
});
```

**Go:** a context cancelled by `signal.NotifyContext`, then `srv.Shutdown(ctx)` with a timeout slightly under the grace period.

Three languages, one shape: stop accepting, finish what is in flight, exit before the grace period ends. Always have the last step, or a stuck request turns a clean shutdown into a kill.

## The grace period is a budget

If your longest legitimate request is 12 seconds and the grace period is 10, every deploy drops that request. Two levers:

- **raise the grace period** to comfortably exceed the slowest request (`terminationGracePeriodSeconds: 45`);
- **lower the tail latency** with a request timeout below the grace period, so a pathological request fails fast and the rest drain.

Write both numbers down. `grep -rn "grace\|timeout" deploy/` and check they agree. In Kubernetes, three separate values must line up: the pod's grace period, the load balancer's deregistration delay, and the application's own shutdown timeout.

## Readiness, so traffic stops before the process does

A container that is alive but draining should fail its readiness check, so the load balancer removes it. Sequence to aim for:

1. Platform sends SIGTERM.
2. Application flips its health endpoint to "not ready" (still serving existing connections).
3. Load balancer removes it over the next few seconds.
4. Application finishes in-flight requests and exits 0.

Getting step 2 wrong is why "we scaled down and users saw errors" happens: traffic arrived after the process had closed its listener.

```python
draining = False

@app.get("/healthz")
def healthz():
    if draining:
        return JSONResponse({"status": "draining"}, status_code=503)
    return {"status": "ok"}
```

## Debugging a shutdown

```bash
docker run -d --name t app:test
docker logs -f t &
docker stop -t 20 t
docker inspect t --format '{{.State.ExitCode}} {{.State.Error}}'
```

Exit code 137 means SIGKILL: either your handler did not run, or it took too long. Exit code 143 means SIGTERM terminated the process — often fine, but a handler that exits immediately still drops in-flight work.

**The test that finds this before a client does:** send a slow request, deploy, and check whether the response completed. Do it in staging, on purpose, once a week. It takes four minutes and prevents the class of incident that costs a client's trust.

## What to write in the runbook

One paragraph, in the deployment README:

> The application receives SIGTERM on stop. It marks itself not-ready, finishes in-flight requests
> for up to 20 seconds, and exits. The pod grace period is 30 seconds; the load balancer
> deregistration delay is 15 seconds. If shutdown takes longer than 30 seconds, the process is
> killed and those requests fail — check the drain log for `timeout`.

A runbook that names the numbers is a runbook someone can act on. A runbook that says "the service shuts down gracefully" is a wish.

:::resources
WATCH | Docker stop graceful shutdown signals | https://www.youtube.com/results?search_query=docker+stop+graceful+shutdown+sigterm+pid+1 | 15 min; why the shell eats the signal
WATCH | Kubernetes pod termination lifecycle | https://www.youtube.com/results?search_query=kubernetes+pod+termination+graceful+shutdown+explained | 25 min; the sequence, with the delays
READ | Pod lifecycle | https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/ | termination, grace periods, readiness
:::

:::practice "Four minutes that save a client"
1. Build a service with a 3-second endpoint and an exec-form `CMD`. Deploy it.
2. Start the slow request, immediately stop the container with a 10-second grace, and confirm the response completed.
3. Break it: change to shell form, repeat, and record the exit code. Then fix it with `exec` in a start script and confirm the fix.
:::

:::checklist
- I know who PID 1 is in my image.
- My application handles SIGTERM and exits within the grace period.
- Readiness fails before the process closes its listener.
- I have tested a deploy during a slow request.
:::
