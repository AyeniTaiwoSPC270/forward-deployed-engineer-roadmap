# 18 · The virtual network

> A cloud network is a drawing you can click: subnets, a route table, a gateway, and a policy on every hop. Learn to read the drawing and half of the support tickets answer themselves.

## The pieces

| Piece | What it is | The thing that breaks |
|---|---|---|
| **VPC / VNet** | your private address space | overlapping CIDRs with another network |
| **Subnet** | a slice of it, in one availability zone | too small; not enough free addresses |
| **Route table** | where packets go | missing entry, wrong target |
| **Internet gateway** | public access | absent in a "public" subnet |
| **NAT gateway** | outbound-only access | absent in a private subnet; costs money |
| **Security group** | per-interface allow-list | wrong source, missing egress |
| **Network ACL** | per-subnet allow/deny | asymmetric rules blocking replies |
| **Load balancer** | entry point, health checks | wrong target group, wrong health path |

## Public and private subnets, honestly

A subnet is "public" only because its route table sends `0.0.0.0/0` to an internet gateway, and its instances have public addresses. There is no flag. Two subnets can be identical in every respect except one route, and only one is reachable from outside.

The pattern you will meet: load balancer in public subnets, application in private, database in private with a security group that accepts only the application group. Learn it because you will be asked to draw it in an interview, and because deviating from it needs a reason.

## Address planning, which you only get to do once

A `/16` gives 65,536 addresses; each `/24` subnet gives 251 usable in AWS (five are reserved). Plan for growth in threes: production, staging, future. Overlapping CIDRs between a customer's VPC and your office network, or between two VPCs they want to peer, is an unfixable problem — addresses cannot be changed without rebuilding.

If you are asked to design one: `/16` for the VPC, `/20` per subnet tier (4,091 addresses), and never `/28` unless the provider forces it.

## Peering and the routes that are missing

Two VPCs talk through a peering connection, which must be accepted by both sides and routed by both sides.

Checklist for "VPC A cannot reach VPC B":

1. Peering connection state is `active`.
2. Route table in A has `B's CIDR → peering`.
3. Route table in B has `A's CIDR → peering`. ← most commonly forgotten
4. Security group in B allows the source CIDR or group.
5. No overlapping CIDRs (peering refuses overlapping ranges).

Step 3 is the one that produces a strange intermediate state: one direction works, the other does not. Asymmetric routing, and it looks like an application bug because the health check passes.

## Load balancers, and what they actually do

An application load balancer terminates connections, checks health, and forwards to targets in a target group.

Four settings cause most incidents:

- **Health check path and expected code.** A `200` return on `/` and a check on `/health` returning `301` marks every target unhealthy. Read the expected code.
- **Idle timeout versus application timeout.** The balancer silently closes a connection at 60 s; a long report request dies with no error in the app log. Raise the idle timeout or make the request asynchronous.
- **Draining.** On deregistration, in-flight requests should finish. Without draining, a deploy produces `502`s.
- **Sticky sessions.** Needed for a stateful app that stores sessions in memory, and a sign that the app should share state instead.

And the diagnostic that saves an hour: the balancer's own access log. It records the target chosen, the response time, and the error, which is the one place where "the client saw 502" and "the app saw nothing" are reconciled.

## Where containers change the picture

In a container platform, the network has more layers: a pod network, a service name, an ingress. The same four boxes from chapter 9 apply, plus one more: is the name resolving to a cluster IP (which exists only inside the cluster) or to something external?

```bash
kubectl exec -it deploy/app -- sh -c 'getent hosts db; nc -zv db 5432'
kubectl get endpointslices -A | head
```

A service with no endpoints sends traffic nowhere and the error is a timeout, not a `404`. That single sentence explains many first-Kubernetes-deploy mysteries.

## Drawing it

When you join an engagement, draw the network. One page, pen and paper, then photograph it into your notes.

- Boxes for subnets, labelled with CIDR and zone.
- Arrows for traffic, labelled with port.
- The load balancer at the edge, the database at the back.
- Any peering, VPN, or private link crossing out.
- Mark each arrow with the policy that permits it.

The drawing is wrong for a week and then becomes the most useful artefact you own. It is also the thing the customer's own team will ask to borrow, which is a good sign about your value.

:::resources
WATCH | AWS VPC Explained | https://www.youtube.com/results?search_query=aws+vpc+explained+subnets+route+tables | 40 min; the pieces and how they connect
WATCH | VPC Peering and Transit Gateway | https://www.youtube.com/results?search_query=vpc+peering+transit+gateway+explained | 30 min; connecting networks
READ | AWS — VPC subnet sizing | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html | reserved addresses, explained
:::

:::practice "Draw and break"
1. Draw the network of a cloud account you can see, with CIDRs and ports.
2. Break one direction of a peering route deliberately in a sandbox and record the exact symptom.
3. Misconfigure a health check path and show the target being marked unhealthy.
4. Find the load balancer access log and read one `502` from end to end.
:::

:::checklist
- I know "public subnet" means a route, not a setting.
- I can list the five checks for a peering failure.
- I know the four load balancer settings that cause incidents.
- I can draw a network from its resources.
:::
