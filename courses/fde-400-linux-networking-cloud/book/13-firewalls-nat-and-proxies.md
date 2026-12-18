# 13 · Firewalls, NAT and proxies

> Most "the network is broken" tickets are a policy saying no, quietly, in a console nobody opens.

## Three layers of saying no

| Where | What it looks at | Symptom when it blocks |
|---|---|---|
| Host firewall (`ufw`, `firewalld`, `iptables`) | packets arriving at the interface | timeout or refused, depending on the rule |
| Cloud security group / firewall | packets entering or leaving an instance | silent drop → timeout |
| Cloud network ACL / subnet policy | packets crossing a subnet boundary | silent drop → timeout |
| Proxy / egress gateway | the application-level request | `403` from the proxy, or connection refused |

The order to check is the reverse of your instinct: **the thing closest to the process first**. Host firewall and listening address take seconds; the console needs a login and a ticket.

## Host firewalls

```bash
sudo ufw status verbose
sudo firewall-cmd --list-all
sudo iptables -S | head -40
sudo nft list ruleset | head -40
```

`ufw` and `firewalld` are front ends to the same kernel machinery. Read the effective rules, not the config file. Two facts settle most cases:

- Is there a rule allowing the port from the source address, in the right direction?
- Is the default policy `DROP` (silent) or `REJECT` (refused)? Silent drops produce timeouts that look like routing problems.

A quick, honest test from the client:

```bash
nc -zv -w 3 10.42.7.19 5432     # connect succeeds?
curl -v --max-time 3 telnet://10.42.7.19:5432   # same, with detail
```

Then from the server: `sudo tcpdump -ni any 'tcp port 5432 and host 10.42.7.5'`. If packets arrive and nothing answers, the host firewall or the process is the problem. If nothing arrives, the block is upstream.

## Security groups, which are not firewalls in the usual sense

A cloud security group is a stateful allow-list attached to an instance or an interface. Stateful means: if you allow the reply, you do not need an inbound rule for it. Two consequences that surprise people:

- **There is no deny rule.** Everything not allowed is denied. You cannot "block" a specific address; you allow everything else instead.
- **Outbound rules exist and are often the cause.** An instance that suddenly cannot call an API may have a restrictive egress rule, or no rule at all after a subnet change.

Referencing a security group as a source, rather than a CIDR, is better practice: "allow 5432 from the app security group" survives autoscaling and subnet changes; "allow 5432 from 10.42.7.0/24" does not.

Network ACLs are the opposite: stateless, subnet-level, ordered, with explicit allow and deny. A common failure is an ACL that allows inbound but not the ephemeral reply ports, so nothing works and both rules look "present".

## NAT and the outbound-only world

A private subnet reaches the internet through a NAT gateway. Your instance's source address is rewritten; the far end sees the gateway's address.

Three operational facts:

- **Outbound works, inbound does not start.** For a vendor that must call you, you need a public entry point: a load balancer, or a tunnel.
- **The far end sees one address for all your hosts.** Rate limits and allow-lists apply to the whole account, not one server. Five instances retrying produce five times the traffic from one address, and a ban follows.
- **A NAT gateway has an hourly cost and a per-gigabyte cost.** Data through NAT is frequently the largest surprise on a small cloud bill. Pulling container images through NAT is a classic way to spend $200 a month on nothing.

If the failure is "can reach nothing at all, not even DNS", check whether there is a NAT gateway in the route table at all. A private subnet with no `0.0.0.0/0` entry cannot reach the internet, and no host-level change will fix it.

## Proxies, the ones with opinions

Enterprises route egress through a proxy. It can break you in four ways.

1. **HTTP proxy variables ignored by your client.** `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` are honoured by `curl` and `requests`, and ignored by others. Check `env | grep -i proxy` and read your client's documentation.
2. **TLS interception.** The proxy re-signs traffic with a corporate CA. Your client fails certificate verification, correctly. The fix is to trust the corporate root, which is a security decision, not a workaround.
3. **Allow-list by domain.** A direct IP connection fails; the same host by name may pass. Some proxies require the `CONNECT` method for HTTPS and deny it for unusual ports.
4. **No proxy for internal traffic.** `NO_PROXY` must include internal domains, or internal calls go out and come back, badly.

Test the path explicitly:

```bash
curl -v --max-time 5 --proxy http://proxy.corp:3128 https://api.customer.com/healthz
echo $HTTPS_PROXY $NO_PROXY
```

## The egress question, in a template

When something cannot call something, write this and fill it in. It takes five minutes and prevents a day of guessing.

```
Source:      host/interface/address
Target:      name → address : port
Direction:   outbound from source, inbound to target
Host fw:     rules checked?  result:
SG/NACL:     allowed?        by which rule:
Route:       ip route get <target>
Proxy:       required?       allow-listed?
Evidence:    tcpdump on both ends, curl -v output
Owner:       who can change the policy
```

Every field is a fact you can collect. When all six are green and it still fails, the problem is above the network — an application binding, or an authentication step — and you have saved yourself the wrong half of the investigation.

:::resources
WATCH | iptables and firewalld Explained | https://www.youtube.com/results?search_query=iptables+firewalld+explained | 30 min; chains, policies, and how to read rules
WATCH | NAT Explained | https://www.youtube.com/results?search_query=nat+explained+network+address+translation | 20 min; what rewriting does to a connection
READ | AWS — Security groups vs network ACLs | https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html | stateful versus stateless, from the source
:::

:::practice "Prove where the block is"
1. On a host you control, block a port with `ufw deny` and with `iptables -j DROP`. Compare the client error for `REJECT` and `DROP`.
2. Run `tcpdump` on the server while connecting from the client. Confirm you can tell "arrived and ignored" from "never arrived".
3. Set up a forward proxy (squid or `mitmproxy` locally) and make one HTTP client use it, then one that ignores the variable. Record the difference.
:::

:::checklist
- I check the host firewall before the cloud console.
- I know security groups are stateful allow-lists with no deny rule.
- I know outbound rules exist and can be the cause.
- I can explain why inbound fails behind NAT.
- I have written the egress template for at least one real case.
:::
