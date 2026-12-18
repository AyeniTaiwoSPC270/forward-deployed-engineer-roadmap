# FDE-310 · Answer Key

## `Q1` (12, ~0.83 each)

1. `A` = IPv4 address; `AAAA` = IPv6 address; `CNAME` = alias pointing to another name.
2. Resolvers may cache the old record for up to 300 seconds — so changes propagate unevenly for 5 minutes.
3. `301` is cached (often permanently by browsers). After a bad `301`, users keep going to the old place until their cache clears — hence 307/302 for temporary moves.
4. Between the proxy and the upstream: nginx could not get a valid response. Check the upstream is running and that `proxy_pass` points at the right host:port.
5. The upstream did not respond within the configured timeout — usually the app is slow or blocked, and `proxy_read_timeout` (or the app's own query) is the suspect.
6. `l` listening sockets only, `t` TCP, `n` numeric (no DNS resolution), `p` show the process.
7. Owner read+write, group read, others nothing.
8. New files get `666 & ~022 = 644`; new directories get `777 & ~022 = 755`.
9. `journalctl -u <unit> -n 100 --no-pager` and `systemctl cat <unit>` (or run the command by hand).
10. 22 SSH, 80 HTTP, 443 HTTPS, 5432 Postgres. A public database port is scanned constantly and exposes your data to brute force — it belongs on a private network.
11. Nothing listening on 8080 (wrong port), listening on `127.0.0.1` only while you connect from outside, or a firewall/security group blocking it.
12. `ping` tests ICMP reachability only — the web server can be down, the port closed, TLS broken, or the app returning 500 while the host answers ping.

---

## `E1` (20)

1. **DNS (7).** Evidence: `dig +trace`, or an unexpected IP in `dig`. Next: compare against the expected record, check TTL and the old record still cached. Fix: correct the record, lower TTL in advance next time.
2. **TLS (7).** Evidence: `openssl s_client -connect host:443 -servername host` shows chain or protocol errors. Next: `curl -vk` from the failing client, check expiry, SNI, intermediate chain. Fix: serve the full chain, correct the hostname, or fix client trust.
3. **Proxy/upstream (6).** Evidence: nginx `error.log` ("connect() failed"), `ss -ltnp` shows nothing on the upstream port. Next: `curl` the upstream directly. Fix: point `proxy_pass` at the live port, and add a healthcheck so a dead upstream drains out.

**Total 20.** Below 14 → redo `A1` scenarios 1–3.
