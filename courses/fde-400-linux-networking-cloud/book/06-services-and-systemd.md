# 6 · Services: systemd and what it actually does

> A service is a process with a promise: it starts at boot, it restarts when it dies, and its logs go somewhere you can find. On modern Linux, `systemd` is the thing that keeps that promise.

## The unit file

```ini
# /etc/systemd/system/app.service
[Unit]
Description=Inventory API
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
User=app
Group=app
WorkingDirectory=/srv/app
EnvironmentFile=/etc/app/app.env
ExecStart=/srv/app/venv/bin/python -m app.server
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
LimitNOFILE=65535
NoNewPrivileges=true
PrivateTmp=true
ReadWritePaths=/var/lib/app

[Install]
WantedBy=multi-user.target
```

Read it as a contract. `User` fixes the identity from chapter 4. `EnvironmentFile` is where secrets live, at mode `600`. `Restart=on-failure` is the promise. `TimeoutStopSec=30` gives the app time to finish what it is doing before `SIGKILL`.

`After=` orders start attempts; it does *not* guarantee the other thing is ready. That is what `Wants` plus a real readiness check is for. This distinction causes a large share of "it fails at boot but works when I restart it by hand".

## The commands you will type a thousand times

```bash
sudo systemctl daemon-reload        # after editing a unit file — always
sudo systemctl start app
sudo systemctl stop app
sudo systemctl restart app
sudo systemctl reload app           # config change, no downtime, if supported
sudo systemctl enable --now app     # start now and at every boot
systemctl status app                # state, main pid, last log lines
systemctl cat app                   # the effective unit, with drop-ins
systemctl show app -p Restart -p ExecStart
```

`daemon-reload` is the step everyone forgets. Editing a unit without it, then restarting, runs the old file and produces an hour of confusion.

`systemctl status` is a summary, not a log. The log is `journalctl -u app`.

## Drop-ins instead of edits

Do not edit a vendor's unit file; it will be replaced by the next package update. Override it:

```bash
sudo systemctl edit app      # creates /etc/systemd/system/app.service.d/override.conf
```

```ini
[Service]
Environment=LOG_LEVEL=debug
LimitNOFILE=65535
```

`systemctl cat app` shows the base unit and every drop-in, in order. That is how you answer "why is this limit not applied".

## Timers instead of cron

```ini
# /etc/systemd/system/report.service
[Unit]
Description=Nightly report

[Service]
Type=oneshot
User=app
ExecStart=/srv/app/venv/bin/python -m app.report
```

```ini
# /etc/systemd/system/report.timer
[Unit]
Description=Run the report at 02:15

[Timer]
OnCalendar=*-*-* 02:15:00
Persistent=true
RandomizedDelaySec=120

[Install]
WantedBy=timers.target
```

`Persistent=true` runs a missed job after downtime. Timers log to the journal, can be inspected with `systemctl list-timers`, and cannot silently overlap. That is why they are better than cron for anything that matters.

## The journal

```bash
journalctl -u app -n 200 --no-pager
journalctl -u app --since '15 min ago'
journalctl -u app -p err -b
journalctl -u app --since today -o json-pretty | head
journalctl -k -b -1            # kernel log from the previous boot
journalctl --disk-usage
```

Flags worth knowing: `-b` this boot, `-b -1` the previous one, `-p err` priority error and above, `-f` follow, `--since`/`--until` time filters, `-o json` structured output.

`-b -1` is the flag that solves "it crashed last night and I restarted it". The evidence is in the previous boot, and without that flag you are looking at the clean log of the fresh start.

Journal size is capped in `/etc/systemd/journald.conf` (`SystemMaxUse=`). On a small disk, an uncapped journal is a disk-full outage waiting for a busy week.

## When a unit will not start

The order that finds the cause fastest:

1. `systemctl status app` — the last ten lines usually name it.
2. `journalctl -u app -n 50 --no-pager` — the actual error.
3. Run `ExecStart` by hand, as the service user, from the unit's `WorkingDirectory`, with the environment loaded: `sudo -u app env $(cat /etc/app/app.env | xargs) /srv/app/...`. A different result by hand means an environment difference — usually `PATH`, a missing variable, or a relative path.
4. `systemd-analyze verify /etc/systemd/system/app.service` — syntax and ordering problems.
5. `sudo systemd-analyze blame` and `critical-chain` — slow boot, not a failed unit.

Failures with the same symptom and different causes: permission denied on the binary, wrong `WorkingDirectory`, missing environment variable, port already in use (see chapter 5 for `ss`), and a `Type=` mismatch — `Type=simple` for a program that forks means `systemd` loses track of the real process and restarts the wrong thing.

## What this buys you

A service manager turns "run this in `tmux` and hope" into a state you can query. That is the difference between an FDE who can hand a system over and one who is on call for ever. If the customer's app runs under `nohup` on a host nobody logs into, writing a unit file is often the highest-value change in the first week.

:::resources
WATCH | systemd Tutorial for Beginners | https://www.youtube.com/results?search_query=systemd+tutorial+for+beginners | 45 min; units, services, targets
WATCH | journalctl Explained | https://www.youtube.com/results?search_query=journalctl+explained+linux | 20 min; filtering logs by unit and time
READ | `man 5 systemd.service` | https://man7.org/linux/man-pages/man5/systemd.service.5.html | every directive, including the ones you will need at 02:00
:::

:::practice "Write a unit for something real"
1. Wrap a long-running Python script in a service unit. Enable it, reboot, confirm it came back.
2. Break it on purpose: wrong `WorkingDirectory`. Read `journalctl -u` and fix it without help.
3. Add a timer that runs a one-shot job every 5 minutes and prove it fired by reading the journal.
:::

:::checklist
- I can write a unit file with the six directives that matter.
- I always run `daemon-reload` after an edit.
- I use drop-ins, not edits, to override a vendor unit.
- I know `-b -1` exists.
- I can reproduce a service's environment by hand to find the difference.
:::
