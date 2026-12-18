"""FDE-130 Lab 6 — reference solution: an unbalanced BST and a size-k heap."""

import argparse
import heapq
import json
import sys


class TreeError(Exception):
    code = 71


class FileError(TreeError):
    code = 65


class ConfigError(TreeError):
    code = 65


class Node:
    __slots__ = ("value", "left", "right")

    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    def height(self):
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return -1
        return 1 + max(self._height(node.left), self._height(node.right))

    def insert(self, value):
        self.root, added, probes = self._insert(self.root, value, 0)
        if added:
            self.size += 1
        return probes

    def _insert(self, node, value, probes):
        if node is None:
            return Node(value), True, probes + 1
        probes += 1
        if value < node.value:
            node.left, added, probes = self._insert(node.left, value, probes)
        elif value > node.value:
            node.right, added, probes = self._insert(node.right, value, probes)
        else:
            return node, False, probes
        return node, added, probes

    def search(self, value):
        probes = 0

        def walk(node):
            nonlocal probes
            while node is not None:
                probes += 1
                if value == node.value:
                    return True
                node = node.left if value < node.value else node.right
            return False

        return walk(self.root), probes

    def delete(self, value):
        self.root, removed, probes = self._delete(self.root, value, 0)
        if removed:
            self.size -= 1
        return removed, probes

    def _delete(self, node, value, probes):
        if node is None:
            return None, False, probes
        probes += 1
        if value < node.value:
            node.left, removed, probes = self._delete(node.left, value, probes)
            return node, removed, probes
        if value > node.value:
            node.right, removed, probes = self._delete(node.right, value, probes)
            return node, removed, probes
        # found
        if node.left is None:
            return node.right, True, probes
        if node.right is None:
            return node.left, True, probes
        successor = node.right
        while successor.left is not None:
            successor = successor.left
        node.value = successor.value
        node.right, _, probes = self._delete(node.right, successor.value, probes)
        return node, True, probes

    def min(self):
        if self.root is None:
            return None
        node = self.root
        while node.left is not None:
            node = node.left
        return node.value

    def max(self):
        if self.root is None:
            return None
        node = self.root
        while node.right is not None:
            node = node.right
        return node.value

    def inorder(self):
        out, stack, node = [], [], self.root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.value)
            node = node.right
        return out


ARITY = {"insert": 1, "search": 1, "delete": 1, "min": 0, "max": 0,
         "inorder": 0, "height": 0, "size": 0}


def read_lines(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().splitlines()
    except OSError:
        raise FileError(f"no such file: {path}")


def run_bst(path):
    tree = BST()
    out = []
    for number, raw in enumerate(read_lines(path), start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        op, args = parts[0], parts[1:]
        if op not in ARITY:
            raise TreeError(f"line {number}: unknown op: {op}")
        if len(args) != ARITY[op]:
            raise TreeError(
                f"line {number}: {op} takes {ARITY[op]} argument(s), got {len(args)}"
            )
        probes = 0
        if op in ("insert", "search", "delete"):
            try:
                value = int(args[0])
            except ValueError:
                raise TreeError(f"line {number}: not an integer: {args[0]}")
            if op == "insert":
                probes = tree.insert(value)
                result = None
            elif op == "search":
                result, probes = tree.search(value)
            else:
                result, probes = tree.delete(value)
        elif op == "min":
            result = tree.min()
        elif op == "max":
            result = tree.max()
        elif op == "inorder":
            result = tree.inorder()
        elif op == "height":
            result = tree.height()
        else:
            result = tree.size
        out.append(json.dumps({"line": number, "op": op, "value": result,
                               "size": tree.size, "height": tree.height(),
                               "probes": probes}))
    return out


def topk(k, path):
    heap = []
    n = 0
    for number, raw in enumerate(read_lines(path), start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        try:
            value = int(text)
        except ValueError:
            raise TreeError(f"line {number}: not an integer: {text}")
        n += 1
        if len(heap) < k:
            heapq.heappush(heap, value)
        elif value > heap[0]:
            heapq.heapreplace(heap, value)
    return {"k": k, "n": n, "values": sorted(heap, reverse=True)}


def build_parser():
    parser = argparse.ArgumentParser(prog="trees")
    sub = parser.add_subparsers(dest="command", required=True)
    p_bst = sub.add_parser("bst")
    p_bst.add_argument("ops_file")
    p_topk = sub.add_parser("topk")
    p_topk.add_argument("k")
    p_topk.add_argument("values_file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "bst":
            for line in run_bst(args.ops_file):
                print(line)
        else:
            try:
                k = int(args.k)
            except ValueError:
                raise ConfigError("k must be a positive integer")
            if k < 1:
                raise ConfigError("k must be a positive integer")
            print(json.dumps(topk(k, args.values_file)))
    except TreeError as exc:
        print(f"trees: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
