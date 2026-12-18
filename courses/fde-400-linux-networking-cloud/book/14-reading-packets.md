# 14 · Reading packets

> When the logs disagree, the wire is the referee. A five-minute capture ends arguments that a week of opinions will not.

## Before you capture

Three rules, because a packet capture on a customer network is a sensitive act.

1. **Scope it.** One host, one port, one time window. Capturing everything for an hour can produce gigabytes and, worse, customer payloads.
2. **Get permission.** Captures contain personal data. On an engagement this belongs in the change record, or in the incident record.
3. **Delete it afterwards**, and say so. A file called `capture-all.pcap` on a shared drive is a finding.

## The commands

```bash
sudo tcpdump -ni eth0 -c 200 'host 10.60.4.8 and tcp port 5432'
sudo tcpdump -ni any -w /tmp/db.pcap -c 5000 'host 10.60.4.8'
sudo tcpdump -ni eth0 -A 'tcp port 80' | head -60     # ASCII bodies
sudo tcpdump -r /tmp/db.pcap -nn | head -40
```

Filters are worth learning properly, because a bad filter produces an empty file and a false conclusion.

| Filter | Meaning |
|---|---|
| `host 10.0.0.5` | both directions, that address |
| `src host 10.0.0.5` | one direction |
| `net 10.60.0.0/16` | a subnet |
| `port 443` | either port |
| `tcp port 443 and not host 10.0.0.5` | excluding your own SSH noise |
| `tcp[tcpflags] & tcp-syn != 0` | SYN packets only |
| `icmp` | pings and errors |

## Reading a capture in thirty seconds

The flags column prints like `Flags [S]`, `[S.]`, `[.]`, `[P.]`, `[R]`.

- `[S]` SYN, `[S.]` SYN-ACK, `[.]` ACK, `[P.]` push with ACK, `[R]` reset, `[F.]` finish.

Four shapes cover most incidents:

**Nothing at all.** You configured a filter for the target and see only your own SYN retries. The packet is blocked upstream, or the route is wrong. This is the most useful negative result in networking: it moves the investigation to the firewall.

**SYN, then no SYN-ACK.** The packet arrives and nothing answers. Either nothing is listening on that port, or the host firewall drops it. `ss -tulpn` on the server tells you which in five seconds.

**SYN, SYN-ACK, then RST.** Something is listening and refuses the connection — often a TLS mismatch, a rate limiter, or a proxy rejecting the request.

**Repeated retransmissions.** The connection establishes and then packets go unacknowledged. That is loss, and loss is either a saturated link, a bad MTU, or a path problem. `netstat -s` shows retransmission counters.

## A worked case: the connection that works for small queries only

A customer reports that the dashboard loads but every export fails. Both go to the same API. Small queries succeed; large responses hang and then time out.

The capture on the client shows: SYN, SYN-ACK, request sent, response starts, then silence with repeated retransmissions from the server, then a reset after 30 seconds. The server log says `200 OK, 4.2 MB`.

Reading the packets: the server's packets are full-size (1500 bytes) and vanish at some point in the path. That is the signature of an **MTU problem** — a path with a smaller maximum packet size than the encapsulated one, plus a firewall blocking ICMP "fragmentation needed" messages, which are how the sender is normally told to shrink.

Confirmation: `ping -M do -s 1472 10.60.4.8` fails, `-s 1400` succeeds. The fix is either an MTU setting on the tunnel or an MSS clamp. Nothing in the application was wrong, and no amount of application logging would have found it.

## Wireshark, when the terminal is not enough

`tcpdump -w` then open in Wireshark gives you follow-stream, protocol decode, and timing graphs. Three features earn their place:

- **Follow → TCP stream** shows the conversation as text.
- **Statistics → Conversations** sorts by bytes, revealing the chatty pair.
- **Expert Information** lists retransmissions, resets, zero-window events.

A zero-window event means the receiver's buffer is full and the sender must stop: the application is not reading fast enough. That is a slow consumer, and it looks exactly like a network problem from the client side.

## The cheap alternatives

Before you capture, try these, because they are faster and less sensitive:

```bash
curl -w '\nconnect=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' -so /dev/null https://api.customer.com/healthz
ss -ti                 # per-socket retransmits, RTT, cwnd
nstat -az | grep -i -E 'retrans|drop'
mtr -n -c 20 10.60.4.8
```

`ss -ti` on a busy socket prints RTT and retransmission counts. If retransmits are climbing, you have a network fact, not a theory. `mtr` shows loss per hop, which distinguishes "the whole path is lossy" from "the last hop is".

## What a capture cannot tell you

A capture shows packets, not intent. It will not tell you whether the 403 was correct, whether the data was supposed to be there, or whether the client retried at a higher level. Those are application questions. The discipline is to use the capture to settle a *network* question, then go back up the stack with the answer.

:::resources
WATCH | tcpdump tutorial | https://www.youtube.com/results?search_query=tcpdump+tutorial+filters | 30 min; capture and filter syntax
WATCH | Wireshark Tutorial for Beginners | https://www.youtube.com/results?search_query=wireshark+tutorial+for+beginners | 40 min; reading a stream, finding retransmissions
READ | Wireshark — Follow TCP Stream | https://www.wireshark.org/docs/wsug_html_chunked/ChAdvFollowStreamSection.html | the feature you will use most
:::

:::practice "Capture three shapes"
1. Capture a successful TCP connect and label the three handshake packets by flag.
2. Connect to a port with nothing listening; capture the RST and explain why it is not a timeout.
3. Capture a request to a blackholed address and describe what retransmission looks like in time.
4. Use `ss -ti` during a large download and record the RTT and retransmit counters.
:::

:::checklist
- I scope and get permission before capturing.
- I can read the flag column without a reference.
- I know the four shapes and what each one means.
- I can recognise the MTU signature.
- I delete captures afterwards.
:::
