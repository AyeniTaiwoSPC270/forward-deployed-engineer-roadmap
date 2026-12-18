"""FDE-130 Lab 8 — reference solution: trie suggestions and Levenshtein correction."""

import argparse
import json
import sys


class AutoError(Exception):
    code = 71


class FileError(AutoError):
    code = 65


class ConfigError(AutoError):
    code = 65


class Trie:
    def __init__(self):
        self.root = {}
        self.nodes = 0
        self.max_depth = 0

    def insert(self, word, count):
        node = self.root
        depth = 0
        for char in word:
            nxt = node.get(char)
            if nxt is None:
                nxt = {"$": 0}
                node[char] = nxt
                self.nodes += 1
            node = nxt
            depth += 1
        node["$"] = node.get("$", 0) + count
        self.max_depth = max(self.max_depth, depth)

    def _find(self, prefix):
        node = self.root
        for char in prefix:
            node = node.get(char)
            if node is None:
                return None
        return node

    def completions(self, prefix):
        start = self._find(prefix)
        if start is None:
            return []
        out = []
        stack = [(start, prefix)]
        while stack:
            node, word = stack.pop()
            if node.get("$", 0):
                out.append((word, node["$"]))
            for char, child in node.items():
                if char != "$":
                    stack.append((child, word + char))
        return out

    def prefixes(self):
        seen = set()

        def walk(node, prefix):
            for char, child in node.items():
                if char == "$":
                    continue
                seen.add(prefix + char)
                walk(child, prefix + char)

        walk(self.root, "")
        return seen

    def words(self):
        return self.completions("")


def edit_distance(a, b, cap):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1]
            else:
                cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
        prev = cur
    return prev[-1]


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        raise FileError(f"no such file: {path}")
    trie = Trie()
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        if len(parts) > 2:
            raise AutoError(f"line {number}: too many fields")
        count = 1
        if len(parts) == 2:
            try:
                count = int(parts[1])
            except ValueError:
                raise AutoError(f"line {number}: not an integer: {parts[1]}")
            if count <= 0:
                raise AutoError(f"line {number}: count must be positive: {count}")
        trie.insert(parts[0].lower(), count)
    return trie


def suggest(trie, prefix, limit):
    matches = trie.completions(prefix.lower())
    matches.sort(key=lambda item: (-item[1], item[0]))
    return {"query": prefix, "limit": limit,
            "matches": [{"word": word, "count": count}
                        for word, count in matches[:limit]]}


def correct(trie, word, limit, max_distance):
    query = word.lower()
    found = []
    for candidate, count in trie.words():
        distance = edit_distance(query, candidate, max_distance)
        if distance <= max_distance:
            found.append((distance, count, candidate))
    found.sort(key=lambda item: (item[0], -item[1], item[2]))
    return {"query": word, "limit": limit, "max_distance": max_distance,
            "matches": [{"word": word_, "count": count, "distance": distance}
                        for distance, count, word_ in found[:limit]]}


def bench(trie):
    words = trie.words()
    return {"words": len(words), "nodes": trie.nodes,
            "max_depth": trie.max_depth,
            "prefixes_indexed": len(trie.prefixes())}


def build_parser():
    parser = argparse.ArgumentParser(prog="autocomplete")
    sub = parser.add_subparsers(dest="command", required=True)

    p_suggest = sub.add_parser("suggest")
    p_suggest.add_argument("prefix")
    p_suggest.add_argument("words_file")
    p_suggest.add_argument("--limit", default="5")

    p_correct = sub.add_parser("correct")
    p_correct.add_argument("word")
    p_correct.add_argument("words_file")
    p_correct.add_argument("--limit", default="5")
    p_correct.add_argument("--max-distance", default="2")

    p_bench = sub.add_parser("bench")
    p_bench.add_argument("words_file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "bench":
            print(json.dumps(bench(load(args.words_file))))
            return 0
        try:
            limit = int(args.limit)
        except ValueError:
            raise ConfigError("--limit must be a positive integer")
        if limit < 1:
            raise ConfigError("--limit must be a positive integer")
        trie = load(args.words_file)
        if args.command == "suggest":
            result = suggest(trie, args.prefix, limit)
        else:
            try:
                max_distance = int(args.max_distance)
            except ValueError:
                raise ConfigError("--max-distance must be a non-negative integer")
            if max_distance < 0:
                raise ConfigError("--max-distance must be a non-negative integer")
            result = correct(trie, args.word, limit, max_distance)
        print(json.dumps(result))
    except AutoError as exc:
        print(f"autocomplete: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
