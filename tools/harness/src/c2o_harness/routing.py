"""Harness routing on a simple 3D placement.

The harness runs along a trunk: a graph of nodes (points in the body frame) joined by
straight edges (raceways, tie-down lines). A unit connector joins the trunk at its nearest
node by an axis-parallel (Manhattan) breakout. The length of a wire between two connectors
is

    L = (b_a + path(n_a, n_b) + b_b + 2 s) x (1 + g) x t

with b the Manhattan breakouts, path the shortest trunk path (Dijkstra), s the service loop
at each end, g the growth allowance and t the twist take-up of twisted pairs. Every wire is
recorded on every trunk edge it uses, which gives the bundle count N of each edge for the
derating.
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Trunk:
    nodes: dict[str, np.ndarray]
    edges: list[tuple[str, str]]
    adj: dict[str, list[tuple[str, float]]] = field(default_factory=dict)

    def __post_init__(self):
        self.adj = {n: [] for n in self.nodes}
        for a, b in self.edges:
            if a not in self.nodes or b not in self.nodes:
                raise ValueError(f"trunk edge {a}-{b} names an unknown node")
            w = float(np.linalg.norm(self.nodes[a] - self.nodes[b]))
            self.adj[a].append((b, w))
            self.adj[b].append((a, w))

    @classmethod
    def from_case(cls, spec: dict) -> "Trunk":
        nodes = {k: np.asarray(v, float) for k, v in spec["nodes"].items()}
        return cls(nodes, [tuple(e) for e in spec["edges"]])

    def nearest(self, p: np.ndarray) -> tuple[str, float]:
        """Trunk node nearest to ``p`` by Manhattan distance (ties: node name order)."""
        best = min(sorted(self.nodes), key=lambda n: float(np.abs(self.nodes[n] - p).sum()))
        return best, float(np.abs(self.nodes[best] - p).sum())

    def shortest(self, a: str, b: str) -> tuple[float, list[str]]:
        """Dijkstra: path length and node list from ``a`` to ``b``."""
        dist = {a: 0.0}
        prev: dict[str, str] = {}
        heap = [(0.0, a)]
        seen = set()
        while heap:
            d, u = heapq.heappop(heap)
            if u in seen:
                continue
            seen.add(u)
            if u == b:
                break
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, math.inf) - 1e-15:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        if b not in dist:
            raise ValueError(f"trunk nodes {a} and {b} are not connected")
        path = [b]
        while path[-1] != a:
            path.append(prev[path[-1]])
        return dist[b], path[::-1]


def edge_key(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a <= b else (b, a)


@dataclass
class Route:
    length_m: float
    raw_m: float
    breakout_a_m: float
    breakout_b_m: float
    trunk_m: float
    nodes: list[str]
    edges: list[tuple[str, str]]


def route(trunk: Trunk, pa: np.ndarray, pb: np.ndarray, service_loop_m: float = 0.0,
          growth: float = 0.0, twist: float = 1.0) -> Route:
    na, ba = trunk.nearest(pa)
    nb, bb = trunk.nearest(pb)
    if na == nb:
        # both ends join the trunk at the same node: run directly (Manhattan) if shorter
        direct = float(np.abs(pa - pb).sum())
        if direct < ba + bb:
            raw = direct + 2 * service_loop_m
            return Route(raw * (1 + growth) * twist, raw, direct, 0.0, 0.0, [], [])
        trunk_len, nodes = 0.0, [na]
    else:
        trunk_len, nodes = trunk.shortest(na, nb)
    raw = ba + trunk_len + bb + 2 * service_loop_m
    edges = [edge_key(nodes[i], nodes[i + 1]) for i in range(len(nodes) - 1)]
    return Route(raw * (1 + growth) * twist, raw, ba, bb, trunk_len, nodes, edges)
