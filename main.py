"""Shortest Path Blitz: exact single-source shortest paths, fastest CPU wins.

Reads one case from MAKEFUN_INPUT_DIR (default /input), writes answers to
MAKEFUN_OUTPUT_DIR (default /output).  One Dijkstra run per distinct query
source, stopping as soon as that source's targets are all settled.  When
every edge weight is tiny (<= 4) a bucket (Dial) queue replaces the heap.
Exact Python ints throughout: answers can pass 2**53.
"""
import os
from heapq import heappush, heappop
from operator import itemgetter

INF = 10 ** 30
DIAL_MAX_W = 4


def _dijkstra_heap(adj, dist, touched, src, targets):
    """Heap Dijkstra from src.  Returns when every target is settled."""
    remaining = len(targets)
    dist[src] = 0
    touched.append(src)
    heap = [(0, src)]
    push = heappush
    pop = heappop
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                touched.append(v)
                push(heap, (nd, v))


def _dijkstra_dial(adj, dist, touched, src, targets, max_w):
    """Dial's bucket Dijkstra (all weights in [0, max_w], max_w <= 4)."""
    nb = max_w + 1
    buckets = [[] for _ in range(nb)]
    buckets[0].append((src, 0))
    dist[src] = 0
    touched.append(src)
    remaining = len(targets)
    pending = 1
    cur = 0
    while pending:
        b = buckets[cur % nb]
        while b:
            v, d = b.pop()
            pending -= 1
            if d != dist[v]:
                continue
            if v in targets:
                remaining -= 1
                if remaining == 0:
                    return
            for to, w in adj[v]:
                nd = d + w
                if nd < dist[to]:
                    dist[to] = nd
                    touched.append(to)
                    buckets[nd % nb].append((to, nd))
                    pending += 1
        cur += 1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    ans = [0] * q
    if m == 0:
        # No edges: 0 when s == t, else -1.
        base = 3
        for i in range(q):
            s = nums[base + 2 * i]
            t = nums[base + 2 * i + 1]
            ans[i] = 0 if s == t else -1
    else:
        adj = [[] for _ in range(n)]
        max_w = 0
        # One contiguous slice, grouped into triples by zip: the C-driven
        # iteration beats an index loop over the flat number list.
        edge_iter = iter(nums[3:3 + 3 * m])
        for u, v, w in zip(edge_iter, edge_iter, edge_iter):
            if w > max_w:
                max_w = w
            adj[u].append((v, w))
        # Group queries by source, keeping original order.
        by_src = {}
        base = 3 + 3 * m
        qs = nums[base::2]
        ts = nums[base + 1::2]
        for i, (s, t) in enumerate(zip(qs, ts)):
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(t, i)]
            else:
                lst.append((t, i))
        dist = [INF] * n
        touched = []
        use_dial = max_w <= DIAL_MAX_W
        for s, qlist in by_src.items():
            targets = set(map(itemgetter(0), qlist))
            if len(targets) == 1 and s in targets:
                # Every query from this source asks for the source itself.
                for _, i in qlist:
                    ans[i] = 0
                continue
            if use_dial:
                _dijkstra_dial(adj, dist, touched, s, targets, max_w)
            else:
                _dijkstra_heap(adj, dist, touched, s, targets)
            for t, i in qlist:
                d = dist[t]
                ans[i] = d if d != INF else -1
            for v in touched:
                dist[v] = INF
            del touched[:]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
