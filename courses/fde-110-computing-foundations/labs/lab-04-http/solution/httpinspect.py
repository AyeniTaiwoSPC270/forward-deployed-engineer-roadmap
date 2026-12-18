#!/usr/bin/env python3
"""httpinspect.py — parse a captured HTTP/1.1 response and report defects."""

import json
import sys
from pathlib import Path


def fail(message: str, code: int):
    print(message, file=sys.stderr)
    sys.exit(code)


def split_head(raw: bytes):
    for marker in (b"\r\n\r\n", b"\n\n"):
        if marker in raw:
            head, _, body = raw.partition(marker)
            return head, body
    return raw, b""


def parse_head(head: bytes):
    text = head.replace(b"\r\n", b"\n").decode("latin-1")
    lines = text.split("\n")
    if not lines or not lines[0].startswith("HTTP/"):
        fail("not an HTTP response: missing status line", 65)
    parts = lines[0].split(" ", 2)
    if len(parts) < 2:
        fail("malformed status line", 65)
    try:
        status = int(parts[1])
    except ValueError:
        fail("malformed status code", 65)
    reason = parts[2] if len(parts) > 2 else ""
    headers = {}
    folded = False
    for line in lines[1:]:
        if not line:
            continue
        if line[0] in " \t":
            folded = True
            continue
        if ":" not in line:
            continue
        name, _, value = line.partition(":")
        name = name.strip().lower()
        value = value.strip()
        if name in headers:
            headers[name] = f"{headers[name]}, {value}"
        else:
            headers[name] = value
    return parts[0], status, reason, headers, folded


def decode_chunked(body: bytes):
    """Return (decoded_bytes, issues). Stops at the zero chunk, skips trailers."""
    total = 0
    issues = []
    pos = 0
    while True:
        end = body.find(b"\r\n", pos)
        if end == -1:
            issues.append({"kind": "bad_chunk", "detail": "body ended before a chunk size line"})
            break
        size_line = body[pos:end].split(b";")[0].strip()
        try:
            size = int(size_line, 16)
        except ValueError:
            issues.append({"kind": "bad_chunk", "detail": f"bad chunk size: {size_line!r}"})
            break
        pos = end + 2
        if size == 0:
            break
        chunk = body[pos:pos + size]
        if len(chunk) < size:
            issues.append({"kind": "bad_chunk", "detail": "chunk shorter than its declared size"})
            total += len(chunk)
            break
        total += size
        pos += size
        if body[pos:pos + 2] == b"\r\n":
            pos += 2
        elif body[pos:pos + 1] == b"\n":
            pos += 1
    return total, issues


def main(argv) -> int:
    if len(argv) < 2:
        fail("usage: httpinspect.py <response-file>", 64)
    path = Path(argv[1])
    if not path.is_file():
        fail(f"no such file: {path}", 66)

    raw = path.read_bytes()
    head, body = split_head(raw)
    version, status, reason, headers, folded = parse_head(head)

    issues = []
    chunked = "chunked" in headers.get("transfer-encoding", "").lower()

    content_length = None
    if "content-length" in headers:
        try:
            content_length = int(headers["content-length"])
        except ValueError:
            content_length = None

    if chunked:
        body_bytes, chunk_issues = decode_chunked(body)
        issues.extend(chunk_issues)
    else:
        body_bytes = len(body)

    if chunked and "content-length" in headers:
        issues.append(
            {
                "kind": "chunked_with_length",
                "detail": "both Transfer-Encoding and Content-Length present",
            }
        )
    if not chunked and content_length is not None and content_length != body_bytes:
        issues.append(
            {
                "kind": "length_mismatch",
                "detail": f"Content-Length {content_length} but body is {body_bytes} bytes",
            }
        )
    if "content-type" not in headers:
        issues.append({"kind": "missing_content_type", "detail": "no Content-Type header"})
    if 300 <= status < 400 and "location" not in headers:
        issues.append({"kind": "redirect_without_location", "detail": f"{status} has no Location"})
    if not headers:
        issues.append({"kind": "no_headers", "detail": "empty header block"})
    if folded:
        issues.append(
            {"kind": "obsolete_line_folding", "detail": "header continued on a folded line"}
        )

    issues.sort(key=lambda i: i["kind"])
    result = {
        "version": version,
        "status": status,
        "reason": reason,
        "headers": headers,
        "chunked": chunked,
        "content_length": content_length,
        "body_bytes": body_bytes,
        "issues": issues,
    }
    print(json.dumps(result))
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
