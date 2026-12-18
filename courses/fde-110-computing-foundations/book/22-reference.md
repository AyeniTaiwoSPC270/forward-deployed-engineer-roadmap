# Reference: numbers, ladder, glossary

> The two pages to print. Everything here is used in the chapters and in the job.

## Numbers worth remembering

### Latency

| Where | Latency | Note |
|---|---|---|
| CPU register | ~0.3 ns | the reference point |
| CPU cache (L1) | ~1 ns | |
| RAM | ~100 ns | 300× slower than cache |
| SSD read | 50–150 µs | 1,000× slower than RAM |
| HDD seek | 5–10 ms | the reason old laptops feel broken |
| Same city network | 1–5 ms | |
| Same continent | 20–60 ms | |
| Cross-continent | 100–250 ms | every round trip |

### Sizes

| Thing | Size |
|---|---|
| Page (memory) | 4 KB |
| Block (disk) | 4 KB (typically) |
| TCP/IP header | 40 bytes |
| Ethernet MTU | 1,500 bytes |
| DNS response | 100–500 bytes |
| Typical HTML page | 20–100 KB |
| Typical full page load | 1–5 MB |
| Median web page today | ~2 MB, ~70 requests |

### Ports

| Port | Service |
|---|---|
| 22 | SSH |
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 5432 | PostgreSQL |
| 3306 | MySQL |
| 6379 | Redis |
| 8000 / 8080 / 3000 / 5173 | development servers |

### Status codes

| Code | Meaning | Whose problem |
|---|---|---|
| 200 / 204 | OK / no content | nobody |
| 301 / 302 | moved permanently / temporarily | the client's URL |
| 304 | not modified | nobody |
| 400 | malformed request | client |
| 401 / 403 | not authenticated / not permitted | client credentials |
| 404 | no such resource | client path |
| 409 / 422 | conflict / invalid | client payload |
| 429 | rate limited | client should back off |
| 500 | server error | server |
| 502 / 503 / 504 | bad gateway / unavailable / timeout | server or proxy |

### Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | general error |
| 64 | usage error (sysexits) |
| 66 | input missing |
| 73 | cannot create output |
| 126 | cannot execute (permission) |
| 127 | command not found |
| 130 | interrupted (Ctrl+C) |
| 137 | killed (128 + SIGKILL, often OOM) |

## The diagnostic ladder

```
0. Reproduce, and read the exact error.
1. Name:        nslookup <host>;  dig +short <host> @1.1.1.1
2. Reach:       ping -c 3 <host>;  curl -v telnet://<host>:<port>
3. Trust:       openssl s_client -connect <host>:443 -servername <host>
4. Protocol:    curl -i <url>   (status + headers + body)
5. Application: tail the app log for that request id/time
6. Resources:   uptime; free -h; df -h; ss -s
7. Client:      private window, cache off, another device
8. Change:      what changed in the last 24h (code, config, DNS, cert)
```

Timing, in one line:

```bash
curl -s -o /dev/null -w \
'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' \
  <url>
```

## The symptom → stage table

| Symptom | Stage | First command |
|---|---|---|
| "server not found" instantly | DNS | `nslookup <host>` |
| hangs, then times out | TCP / firewall | `curl -v --connect-timeout 5` |
| "connection refused" | TCP, nothing listening | `ss -lntp \| grep <port>` |
| certificate warning | TLS | `openssl s_client ...` |
| 401 / 403 | HTTP, credentials | `curl -i` with and without the token |
| 500 | application | app log for the request |
| 502 / 504 | proxy → backend | is the backend process alive? |
| page loads, data wrong | application / response body | `curl -i`, compare with the DB |
| blank page, console error | client JS | DevTools console |
| fine in curl, fails in browser | CORS / cookies / mixed content | Network tab |
| fast, then slow after a minute | memory | `free -h`, swap |
| slow only for one customer | client machine / network | their specs, their network |
| works on Wi-Fi, fails on mobile | DNS / IPv6 / firewall | `nslookup` on both |

## Glossary

| Term | Meaning |
|---|---|
| **ACL** | access control list; per-user permissions beyond the three modes. |
| **cgroup** | kernel mechanism limiting CPU/memory/IO for a group of processes; what makes containers finite. |
| **CIDR** | address/prefix notation, e.g. `10.0.0.0/8`. |
| **CNAME** | DNS record aliasing one name to another. |
| **Container** | process on the host kernel with namespaces, cgroups and a layered filesystem. |
| **CORS** | browser rule allowing a server to permit cross-origin reads. |
| **CRLF** | carriage return + line feed; Windows line ending that breaks Unix scripts. |
| **DNS** | the system mapping names to addresses. |
| **Egress** | data leaving a network; usually the metered direction in cloud billing. |
| **ETag** | response header holding a version fingerprint, used for `304` responses. |
| **fsync** | force buffered writes to durable storage. |
| **Head-of-line blocking** | a lost packet stalling everything queued behind it. |
| **Hosts file** | local name→address overrides checked before DNS. |
| **Hypervisor** | software running a whole guest operating system. |
| **Idempotent** | repeating the operation has the same effect as doing it once. |
| **Inode** | filesystem metadata record for a file, excluding its name. |
| **IP** | the addressing and routing layer of the internet. |
| **Kernel** | privileged core of the OS: scheduling, memory, filesystems, drivers. |
| **Loopback** | `127.0.0.1` / `::1`; the machine itself. |
| **MTU** | maximum packet size on a link; 1,500 bytes on Ethernet. |
| **Namespace** | kernel isolation of what a process can see (processes, network, mounts). |
| **NAT** | rewriting private addresses to a public one on the way out. |
| **OOM killer** | kernel process that kills memory hogs; victim dies with no log. |
| **Origin** | scheme + host + port; the unit of browser security. |
| **Page fault** | access to a page not in physical memory; a major fault hits disk. |
| **PID** | process identifier. |
| **Port** | 16-bit number selecting a program on a host. |
| **Reverse proxy** | server in front of an app, handling TLS, routing and caching. |
| **RSS** | resident set size; physical memory a process is using. |
| **SNI** | TLS extension naming the site before encryption, so one IP can serve many. |
| **Socket** | address + port pair identifying a connection endpoint. |
| **SSD** | flash storage; microseconds, not milliseconds. |
| **Swap** | disk space used as overflow for RAM; the cause of thrashing. |
| **Syscall** | the only door from user space into the kernel. |
| **TCP** | reliable, ordered, connection-oriented transport. |
| **Thrashing** | memory pressure so severe that the machine spends its time paging. |
| **TLS** | encryption plus authentication for a connection. |
| **TTFB** | time to first byte; how long the server took to start answering. |
| **TTL** | DNS cache lifetime, or packet hop limit. |
| **UDP** | connectionless transport; no ordering, no retransmission. |
| **Virtual memory** | per-process address space mapped to physical pages. |
| **VPS** | virtual private server; a rented VM. |
| **Web Worker** | background thread in a browser, no DOM access. |

:::resources
WATCH | Reference: numbers, ladder, glossary — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+reference+numbers+ladder+glossary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
