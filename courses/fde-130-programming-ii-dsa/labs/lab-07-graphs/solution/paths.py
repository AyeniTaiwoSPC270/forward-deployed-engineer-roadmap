"""FDE-130 Lab 7 — reference solution: BFS, DFS, Dijkstra and topological order."""

import argparse
import heapq
import json
import sys
from collections import deque


class GraphError(Exception):
    code = 71


class FileError(GraphError):
    code = 65


class NodeError(GraphError):
    code = 66


class CycleError(GraphError):
    code = 72


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError:
        raise FileError(f"no such file: {path}")

    adjacency = {}
    nodes = set()
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split()
        if len(parts) > 3:
            raise GraphError(f"line {number}: too many fields")
        source = parts[0]
        adjacency.setdefault(source, [])
        nodes.add(source)
        if len(parts) == 1:
            continue
        target = parts[1]
        weight = 1
        if len(parts) == 3:
            try:
                weight = int(parts[2])
            except ValueError:
                raise GraphError(f"line {number}: not an integer: {parts[2]}")
            if weight <= 0:
                raise GraphError(f"line {number}: weight must be positive: {weight}")
        adjacency.setdefault(target, [])
        nodes.add(target)
        adjacency[source].append((target, weight))

    for source in adjacency:
        adjacency[source].sort(key=lambda edge: edge[0])
    return adjacency, nodes


def require(nodes, name):
    if name not in nodes:
        raise NodeError(f"no such node: {name}")


def bfs(adjacency, start):
    dist = {start: 0}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour, _ in adjacency.get(node, ()):
            if neighbour not in dist:
                dist[neighbour] = dist[node] + 1
                queue.append(neighbour)
    return {"start": start, "dist": dict(sorted(dist.items())), "order": order}


def dfs(adjacency, start):
    order = []
    seen = set()
    stack = [(start, iter(adjacency.get(start, ())))]
    seen.add(start)
    order.append(start)
    while stack:
        node, children = stack[-1]
        for neighbour, _ in children:
            if neighbour not in seen:
                seen.add(neighbour)
                order.append(neighbour)
                stack.append((neighbour, iter(adjacency.get(neighbour, ()))))
                break
        else:
            stack.pop()
    return {"start": start, "order": order}


def dijkstra(adjacency, start, end):
    dist = {start: 0}
    parent = {start: None}
    done = set()
    heap = [(0, start)]
    while heap:
        cost, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        if node == end:
            break
        for neighbour, weight in adjacency.get(node, ()):
            new_cost = cost + weight
            if new_cost < dist.get(neighbour, float("inf")):
                dist[neighbour] = new_cost
                parent[neighbour] = node
                heapq.heappush(heap, (new_cost, neighbour))
    if end not in dist or end not in done:
        return {"start": start, "end": end, "cost": None, "path": []}
    path = []
    node = end
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return {"start": start, "end": end, "cost": dist[end], "path": path}


def topo(adjacency, nodes):
    indegree = {node: 0 for node in nodes}
    for source, edges in adjacency.items():
        for target, _ in edges:
            indegree[target] += 1
    ready = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        node = heapq.heappop(ready)
        order.append(node)
        for neighbour, _ in adjacency.get(node, ()):
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                heapq.heappush(ready, neighbour)
    if len(order) != len(nodes):
        stuck = sorted(node for node, degree in indegree.items() if degree > 0)
        raise CycleError(f"cycle through: {stuck[0]}")
    return {"order": order}


def build_parser():
    parser = argparse.ArgumentParser(prog="paths")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("bfs", "dfs"):
        p = sub.add_parser(name)
        p.add_argument("start")
        p.add_argument("graph_file")
    p_dij = sub.add_parser("dijkstra")
    p_dij.add_argument("start")
    p_dij.add_argument("end")
    p_dij.add_argument("graph_file")
    p_topo = sub.add_parser("topo")
    p_topo.add_argument("graph_file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        adjacency, nodes = load(args.graph_file)
        if args.command == "bfs":
            require(nodes, args.start)
            result = bfs(adjacency, args.start)
        elif args.command == "dfs":
            require(nodes, args.start)
            result = dfs(adjacency, args.start)
        elif args.command == "dijkstra":
            require(nodes, args.start)
            require(nodes, args.end)
            result = dijkstra(adjacency, args.start, args.end)
        else:
            result = topo(adjacency, nodes)
        print(json.dumps(result))
    except GraphError as exc:
        print(f"paths: {exc}", file=sys.stderr)
        return exc.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
