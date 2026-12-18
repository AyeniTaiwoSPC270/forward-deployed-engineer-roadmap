# Packets, IP addresses, and ports

> The internet is not a pipe. It is a postal system: messages are cut into postcards, each postcard is addressed, and each one finds its own way.

When you send a request to a server, nothing travels as a whole. The data is chopped into **packets** of at most about 1,500 bytes, each with a header saying where it came from and where it is going. Routers read the header and forward the packet; they do not know or care what the packets mean. This is why the network can survive a broken link, and why debugging it requires thinking in layers.

## The packet

An IPv4 packet header is 20 bytes of metadata (version, source, destination, TTL, protocol, checksum) followed by the payload. Three fields matter for diagnosis:

- **Source and destination IP** — the addresses.
- **TTL (time to live)** — decremented by every router; at zero the packet is dropped. This is what `traceroute` exploits: ask the network to reveal each hop by letting packets die one at a time.
- **Protocol** — 6 for TCP, 17 for UDP, 1 for ICMP (ping).

The maximum payload is the **MTU**, typically 1,500 bytes on Ethernet. Anything larger is fragmented. VPNs and tunnels shrink the usable MTU, which is why some pages load and others hang — a classic "it works until it doesn't" bug that chapter 14 teaches you to recognise.

## Addresses: public, private, and loopback

IPv4 addresses are 32 bits, written as four numbers. Two kinds matter every day:

| Range | Name | Meaning |
|---|---|---|
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | private | only meaningful inside a network |
| everything else | public | routable on the internet |
| `127.0.0.1` | loopback | this machine, always |
| `0.0.0.0` | any | "listen on every interface" |
| `169.254.x.x` | link-local | DHCP failed; you have no address |

Your laptop has a private address, and your router has a public one. **NAT** (network address translation) rewrites the source address on the way out and remembers which internal machine asked, so replies can be routed back. That is why your machine is not directly reachable from the internet, and why "expose it to the internet" needs a tunnel, a port forward, or a hosting service.

```bash
$ ipconfig | sed -n '/IPv4/p'
   IPv4 Address. . . . . . . . . . . : 192.168.1.42
$ curl -s ifconfig.me
203.0.113.7
```

The first is your private address; the second is how the world sees you. Every "why can't my colleague reach my dev server" ticket is the gap between those two numbers.

The `/8`, `/16`, `/24` notation is a **prefix length**: how many leading bits are fixed. `/24` fixes the first three numbers (256 addresses); `/16` fixes two (65,536). A home network is usually a `/24`; a cloud VPC might be a `/16`.

## IPv6, in one paragraph

IPv6 uses 128-bit addresses, written in hex, and there are enough that every device can have a public one. It removes NAT, adds automatic configuration, and is increasingly common inside cloud platforms and mobile networks. You do not need to memorise it now; you need to recognise it (`2001:db8::1`, `::1` is loopback) and to know that a service can be reachable over IPv4 but not IPv6, which is a real cause of "works on Wi-Fi, fails on mobile data".

## Ports: which program on that machine

An IP address gets a packet to a machine. A **port** (16 bits) gets it to a program. A socket is the pair: `192.168.1.42:5432` means "the program listening on port 5432 of that machine".

| Port | Service | Notes |
|---|---|---|
| 22 | SSH | remote shell |
| 53 | DNS | usually UDP |
| 80 | HTTP | plain web |
| 443 | HTTPS | TLS web |
| 5432 | PostgreSQL | database |
| 6379 | Redis | cache |
| 3000, 5173, 8000, 8080 | dev servers | conventions, not standards |

Ports below 1024 are **privileged**: only root can bind them on Linux. This is why your dev server runs on 8000 and a reverse proxy on 443 forwards to it, and why "permission denied" when binding 80 is not a firewall problem.

```bash
$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8000
200
$ netstat -ano | grep ':8000'
  TCP    0.0.0.0:8000    0.0.0.0:0    LISTENING    14208
```

The `0.0.0.0:8000` is the important part. A server bound to `127.0.0.1:8000` is reachable only from your machine; bound to `0.0.0.0`, it is reachable from your network (firewall permitting). Many "I can't connect from my phone" problems are this one line.

## TCP, UDP, and what the network promises

IP delivers packets, and it is allowed to lose them, duplicate them, or deliver them out of order. Two protocols sit on top:

- **UDP** — adds ports and a checksum. No promises. Used for DNS, video, games, and anything where a late packet is worse than a lost one.
- **TCP** — adds ordering, retransmission, flow control and a connection. Used for HTTP, SSH, databases. A lost packet stalls everything behind it (**head-of-line blocking**), which is why a 2% packet loss makes a page feel broken rather than slightly slow.

Chapter 8 covers TCP's handshake in detail, because its timing is the first thing you measure when a connection is slow.

## Reading a network from the shell

Four commands cover most of the ground:

```bash
$ ping -c 3 example.com
3 packets transmitted, 3 received, 0% packet loss, time 2004ms
rtt min/avg/max/mdev = 18.2/19.1/20.4/0.9 ms

$ traceroute example.com        # may need: tracert example.com on Windows
$ nslookup example.com          # chapter 7
$ curl -v https://example.com 2>&1 | head -20
```

`ping` answers three questions at once: does the name resolve, is the host reachable, and what is the round-trip time. When it fails, the failure message tells you the layer:

| Message | Layer | First thing to check |
|---|---|---|
| `could not find host` | DNS | name, resolver, typo |
| `Request timed out` | routing/firewall | is the host up; is ICMP blocked |
| `Destination host unreachable` | local routing | are you on the network at all |
| `connect: Connection refused` (curl) | TCP | is anything listening on that port |

:::box blue "Latency is not bandwidth"
A 100 Mbit connection with 200 ms latency feels slower than a 10 Mbit connection with 10 ms latency for interactive work, because every click is a round trip. Bandwidth is how wide the pipe is; latency is how long the pipe is. Most "slow internet" complaints are latency, and no amount of bandwidth fixes them. This is also why a database in another region is slow even on a fast connection: each query is at least one round trip.
:::

## Firewalls, in the only detail you need now

A firewall is a list of rules applied to packets: allow or deny, by direction, address, port and protocol. Two facts explain nearly every "port is open/closed" confusion:

1. **A closed port produces a timeout or a refusal**, and the two look different: `connection refused` means something answered "no"; a timeout means nothing answered at all. The first is a service problem, the second is usually a firewall or a dead host.
2. **Outbound and inbound are separate rules.** Corporate networks often allow you out on 443 but block inbound entirely, which is why a tunnel (chapter 13) is the standard way to demo a local server.

## What to practise

1. Run `ipconfig`, `curl ifconfig.me`, and `ping -c 3 1.1.1.1`. Record your private and public addresses and your latency to a public resolver.
2. Start `python -m http.server 8000` and connect from your phone on the same Wi-Fi. If it fails, find out whether the server is bound to `127.0.0.1` or `0.0.0.0`, and whether Windows Firewall is blocking it. Both are real answers; write down which one it was.
3. Run `tracert example.com` and count the hops. Note the first one: that is your router.

Every later chapter assumes this vocabulary. Names come next: the system that turns `example.com` into an address, and the reason "it's always DNS" is a joke with a body count.

:::resources
WATCH | Packets, IP addresses, and ports — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+packets+ip+addresses+ports | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
