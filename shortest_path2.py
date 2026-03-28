#!/usr/bin/env python3
"""shortest_path2 - Multiple shortest path algorithms."""
import argparse, json, heapq
from collections import defaultdict

def dijkstra(graph, source):
    dist = {source: 0}; prev = {}; heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist.get(u, float('inf')): continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd; prev[v] = u; heapq.heappush(heap, (nd, v))
    return dist, prev

def bellman_ford(edges, nodes, source):
    dist = {v: float('inf') for v in nodes}; dist[source] = 0; prev = {}
    for _ in range(len(nodes) - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]: dist[v] = dist[u] + w; prev[v] = u
    for u, v, w in edges:
        if dist[u] + w < dist[v]: return None, None  # negative cycle
    return dist, prev

def floyd_warshall(nodes, edges):
    dist = {u: {v: float('inf') for v in nodes} for u in nodes}
    for u in nodes: dist[u][u] = 0
    for u, v, w in edges: dist[u][v] = min(dist[u][v], w)
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return dist

def reconstruct(prev, target):
    path = []
    while target in prev: path.append(target); target = prev[target]
    path.append(target); path.reverse()
    return path

def main():
    p = argparse.ArgumentParser(description="Shortest path algorithms")
    p.add_argument("file", help="JSON edges [{from,to,weight}]")
    p.add_argument("-s", "--source", required=True)
    p.add_argument("-t", "--target")
    p.add_argument("-a", "--algorithm", choices=["dijkstra","bellman-ford","floyd-warshall"], default="dijkstra")
    args = p.parse_args()
    data = json.loads(open(args.file).read())
    edges = [(e["from"], e["to"], e["weight"]) for e in data]
    nodes = set()
    for u, v, w in edges: nodes.add(u); nodes.add(v)
    graph = defaultdict(list)
    for u, v, w in edges: graph[u].append((v, w))
    if args.algorithm == "dijkstra":
        dist, prev = dijkstra(graph, args.source)
    elif args.algorithm == "bellman-ford":
        dist, prev = bellman_ford(edges, nodes, args.source)
        if dist is None: print("Negative cycle detected!"); return
    else:
        dist_all = floyd_warshall(nodes, edges)
        for v in sorted(nodes):
            d = dist_all[args.source].get(v, float('inf'))
            print(f"  {args.source} -> {v}: {d}")
        return
    if args.target:
        d = dist.get(args.target, float('inf'))
        path = reconstruct(prev, args.target) if args.target in prev else [args.target]
        print(f"Distance: {d}")
        print(f"Path: {' -> '.join(map(str, path))}")
    else:
        for v in sorted(dist): print(f"  {args.source} -> {v}: {dist[v]}")

if __name__ == "__main__":
    main()
