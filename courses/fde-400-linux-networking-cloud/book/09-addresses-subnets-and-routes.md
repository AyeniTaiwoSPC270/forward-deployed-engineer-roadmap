# 9 · Addresses, subnets and routes

> An address is where something is. A route is how to get there. Most "it cannot reach the database" problems are a route, not a database.

## The address is a pair

`10.42.7.19` is not an address on its own. `10.42.7.19/16` is. The `/16` says the first 16 bits are the network and the rest identify the host.

| Prefix | Mask | Hosts | Typical use |
|---|---|---|---|
| `/8` | 255.0.0.0 | 16.7 M | huge private range |
| `/16` | 255.255.0.0 | 65,534 | a VPC, a large office |
| `/24` | 255.255.255.0 | 254 | one subnet |
| `/28` | 255.255.255.240 | 14 | a cloud subnet's reserved space |
| `/32` | 255.255.255.255 | 1 | a single host rule |

Two special cases you will meet constantly: `127.0.0.1/8` is this machine, and `0.0.0.0/0` is "everywhere", which in a security group means "the internet".

Private ranges, from RFC 1918: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Addresses in these ranges are not routable on the public internet; they reach it through NAT, or not at all.

## Two addresses per host, at least

```bash
ip addr show
```

You will see `lo` (loopback), `eth0` or `ens5` (the real interface), and often a second address. The distinction that matters:

- **Is the service listening on `0.0.0.0` or on `127.0.0.1`?** `ss -tulpn` answers this. `127.0.0.1:8000` is reachable only from inside the host; `0.0.0.0:8000` from anywhere the network allows. A service bound to loopback behind a reverse proxy is correct and secure. A service bound to loopback that you are trying to reach from your laptop is the bug.
- **Is the host's address static?** In a cloud it may change on stop/start unless you attached an elastic IP or a private static address. A DNS record pointing at a recycled address is a memorable outage.

## The route table

```bash
ip route
# default via 10.42.0.1 dev eth0 proto dhcp src 10.42.7.19 metric 100
# 10.42.0.0/16 dev eth0 proto kernel scope link src 10.42.7.19
```

Read it as a list of claims: "to reach `10.42.0.0/16`, use this interface directly; for everything else, send to the gateway `10.42.0.1`". Longest prefix wins. If the database is at `10.60.4.8` and the only routes are `10.42.0.0/16` and a default gateway that does not know about `10.60`, packets leave and never come back.

That is the shape of the most common cloud VPC failure: two VPCs, one peering connection that was never accepted, or a route table on one side that has no entry for the other's CIDR. The machine is healthy, the process is healthy, the packets are going nowhere.

## Testing reachability in the right order

```bash
ping -c 3 10.60.4.8            # is there a path at all (ICMP may be blocked)
ip route get 10.60.4.8         # which route would be used
nc -zv 10.60.4.8 5432          # is the port open
curl -v --max-time 5 http://10.60.4.8:8080/healthz
traceroute -n 10.60.4.8
mtr -n -c 10 10.60.4.8
```

`ip route get` is worth memorising: it prints the decision the kernel would make, without sending anything. When it says `via 10.42.0.1` and you expected a direct route, you have your answer before any packet moves.

A blocked ICMP echo does not mean the network is down. Many networks drop `ping` and serve traffic perfectly. `nc -zv` (TCP connect) and `curl` prove more.

## Names, not addresses

You will mostly be handed names. Resolution order comes from `/etc/nsswitch.conf` (usually `files` then `dns`), `/etc/hosts` first, then the resolver in `/etc/resolv.conf`.

```bash
getent hosts db.internal          # what the system actually resolves
dig +short db.internal
cat /etc/resolv.conf
```

`getent` is the honest command because it uses the same path the application does, including `/etc/hosts`. `dig` goes straight to DNS and can disagree — and when it does, the `/etc/hosts` entry is usually the culprit. Chapter 10 is entirely about that.

## The four boxes to draw

For any two things that must talk, you can name the answer to four questions. Draw them on a napkin; it takes two minutes and settles most arguments.

1. **Source address** — which interface and which address does the client use? (Not "the host"; the specific address, because it may be behind NAT.)
2. **Destination address and port** — not the name.
3. **The path** — direct subnet, gateway, peering, VPN, proxy, load balancer. Every hop that can drop.
4. **The policy at each hop** — security group, network ACL, firewall, proxy allow-list.

When a customer says "the app cannot reach the API", those four boxes are the whole investigation. Nine times out of ten one of them is wrong, and the fix is one line in a console that requires an approval.

## NAT, in one paragraph

A host with a private address reaching the internet goes through NAT: the router rewrites the source address and remembers the mapping. Two consequences. Outbound works. Inbound does not, because there is no mapping until something inside starts the conversation. That is why "the vendor needs to call our webhook" fails in a private subnet and why you need a load balancer, a bastion, or an outbound-only poller.

:::resources
WATCH | Subnetting Made Easy | https://www.youtube.com/results?search_query=subnetting+made+easy | 40 min; CIDR, masks, and how to divide a range
WATCH | Linux ip command tutorial | https://www.youtube.com/results?search_query=linux+ip+command+tutorial+iproute2 | 25 min; ip addr, ip route, ip neigh
READ | Cloudflare Learning — What is a subnet? | https://www.cloudflare.com/learning/network-layer/what-is-a-subnet/ | a short, correct primer
:::

:::practice "Four boxes on paper"
1. On a machine you control, run `ip addr`, `ip route`, `ip route get 1.1.1.1` and draw the path to the internet.
2. Start a server on `127.0.0.1:9000` and on `0.0.0.0:9001`. Prove from another host which one is reachable.
3. Pick a real incident story (yours or a public postmortem) and fill the four boxes for it.
:::

:::checklist
- I know why an address needs a prefix.
- I can read a route table and predict where a packet goes.
- I check `ip route get` before I blame a firewall.
- I know the difference between `127.0.0.1` and `0.0.0.0` binding.
- I can explain why inbound traffic fails behind NAT.
:::
