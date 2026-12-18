# 8 · Container networking: bridges, ports, names

> Containers do not have ports; addresses do. Most "connection refused" incidents are a container listening on the wrong interface.

## The default picture

A container runtime creates a bridge network — `docker0` on Linux — and puts each container's network namespace on it with a private address. The host routes between them. Name resolution comes from an embedded DNS server that knows container names on the same network.

```bash
docker network ls
docker network inspect bridge --format '{{json .IPAM.Config}}'
docker run -d --name web nginx:alpine
docker exec web ip addr show eth0
```

Three facts that explain most behaviour:

- **Each container has its own localhost.** `127.0.0.1` inside a container is not the host and not another container.
- **Port publishing is a host-level NAT rule.** `-p 8080:80` maps a host port to a container port; it does not change what the application listens on.
- **A container's name resolves only on a user-defined network**, not on the default bridge. This is the one reason to always create a network.

## Publishing, and the bind address mistake

The most common production failure is an application that listens on `127.0.0.1` inside the container. The port mapping is correct, the container is healthy, and every request is refused, because the listener only accepts connections from inside its own network namespace.

```bash
# inside the container, the listener must cover the container interface
ss -ltnp          # LISTEN 0 0.0.0.0:8000  is right
                  # LISTEN 0 0 127.0.0.1:8000  will fail from outside
```

Fix: bind to `0.0.0.0` (or `::`), and control exposure with the port mapping and the firewall, not with the bind address inside the container.

`-p 0.0.0.0:8080:80` publishes on every host interface, which on a cloud VM is the internet. `-p 127.0.0.1:8080:80` publishes only on loopback, which is what you want behind a reverse proxy. Say which one you mean, every time.

## User-defined networks and service discovery

```bash
docker network create app-net
docker run -d --name db --network app-net postgres:16
docker run -d --name api --network app-net app:1.0
docker exec api getent hosts db
```

Now `api` can reach `db:5432` by name, and `db` is not reachable from any container outside `app-net`. That is a real security improvement over the default bridge, and it costs one flag.

In compose, this is automatic: services share a network whose name is the service name. The DNS record resolves to the container's address, and when a container is replaced the record follows the new one — which is why `db:5432` is more robust than an IP.

## Debugging connectivity, in order

Work outward. Stop as soon as a step answers the question.

```bash
# 1. is the container running and does it have an address?
docker ps --format '{{.Names}} {{.Status}} {{.Ports}}'
docker inspect api --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'

# 2. is anything listening inside?
docker exec api ss -ltn

# 3. can the container reach itself?
docker exec api curl -sS -m 3 http://127.0.0.1:8000/healthz

# 4. can a sibling reach it by name?
docker exec web curl -sS -m 3 http://api:8000/healthz

# 5. can the host reach the published port?
curl -sS -m 3 http://127.0.0.1:8080/healthz

# 6. can the outside world?
curl -sS -m 3 http://<public-ip>:8080/healthz
```

Each step rules out a layer. `connection refused` at step 2 is an application problem; at step 4 it is a network membership problem; at step 6 it is a firewall or a NAT rule, and the container is fine.

## Egress: the part clients care about

Inbound ports get the attention; outbound access causes the incidents. A container that cannot reach `api.partner.com` fails with a DNS error, a TLS error, or a timeout, depending on where the block is.

```bash
docker exec api getent hosts api.partner.com     # DNS
docker exec api nc -vz -w 3 api.partner.com 443 # TCP
docker exec api curl -sS -m 5 https://api.partner.com/ -o /dev/null -w '%{http_code}\n'
```

In a customer network, egress is usually default-deny through a proxy or a firewall with an allow-list. The handover artefact is a table of every host and port the service needs, with a reason. Write it before the security review, not after the first failed deploy.

## Ports, protocols and the platform layer

When the same application runs in a cluster, three things change: services get their own virtual IPs, ports are declared rather than published, and name resolution goes through the cluster DNS. The mental model survives: something is listening on an interface, something routes to it, something resolves the name.

The failure modes also survive, plus one: a service with no ready endpoints returns a connection error at the virtual IP, which looks like a network fault and is actually a readiness problem. `kubectl get endpoints <svc>` is the first command.

## What to write down

A network note that the next engineer can use:

> `api` listens on `0.0.0.0:8000`, published on host loopback only. `db` is on `app-net`, not
> published. Egress needed: `api.partner.com:443`, `smtp.provider.com:587`,
> `registry.example.com:443`. Everything else should be denied by the firewall.

Ten lines that turn a three-hour diagnosis into a five-minute one.

:::resources
WATCH | Docker networking explained | https://www.youtube.com/results?search_query=docker+networking+explained+bridge+network | 25 min; bridges, ports, DNS
WATCH | Docker port publishing and 0.0.0.0 | https://www.youtube.com/results?search_query=docker+port+binding+0.0.0.0+explained | 15 min; where the NAT rule lives
READ | Networking overview | https://docs.docker.com/engine/network/ | the models available and when each applies
:::

:::practice "Six steps to the answer"
1. Run a web server and an API on one user-defined network. Confirm the API is reachable by name and the database is not reachable from a container outside the network.
2. Break the API by binding it to `127.0.0.1` inside the container. Run the six steps and note which step fails.
3. Write the network note for your setup: listener, publish, network membership, egress.
:::

:::checklist
- I know each container has its own loopback.
- I can say where my port is published, and on which host interface.
- I use a user-defined network so names resolve.
- I have a written egress list for the services I run.
:::
