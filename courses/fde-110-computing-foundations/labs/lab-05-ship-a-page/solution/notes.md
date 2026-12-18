# Notes

I served the site with `python -m http.server 8000` from the `site/` directory and exposed it
with an SSH reverse tunnel: `ssh -R 80:localhost:8000 nokey@localhost.run`. That prints a public
URL and forwards requests back to the local server. Both the local and the tunnelled URL returned
the same HTML, which was the point of the exercise: the file did not change, only the path to it.

The home page measured 200 in roughly three milliseconds with about three kilobytes over the
wire on three consecutive loads. The about page and the 404 page measured the same, because they
are the same kind of file with the same stylesheet. Locally there is almost no network, so the
time is dominated by Python starting a request handler and reading a small file from disk.

The slowest page is the home page, but by less than a millisecond, and I do not trust that
difference; it is noise at this scale. To find a real difference I would need to measure the
tunnelled URL, where the round trip to a remote host dominates, and compare the two numbers
directly. That comparison would separate server time from network time, which is the first split
any performance conversation needs.

If I wanted this smaller or faster I would remove the third page and the stylesheet, then inline
the remaining styles. That would cut the request count from two to one per page load. It would
make the site harder to maintain, which is the trade: fewer bytes, more duplication. For three
pages the stylesheet wins; for one page the inline style would.

The 404 page is served by the static server as a normal file when requested directly, so it
returns 200 rather than 404. I noted that rather than pretending otherwise: a real deployment
would configure the host to serve it with a 404 status, and that configuration is exactly the
kind of thing that is invisible until you measure it.
