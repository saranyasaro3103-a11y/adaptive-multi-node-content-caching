"""Schedule on-path interests and returning data using Icarus topology and caches."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from heapq import heappop, heappush
from itertools import count

import networkx as nx
from icarus.execution.network import NetworkModel, NetworkView
from icarus.scenarios.topology import IcnTopology


@dataclass(frozen=True)
class Request:
    request_id: str
    time_ms: int
    client: str
    content: str


@dataclass(frozen=True)
class TraceEvent:
    time_ms: int
    kind: str
    content: str
    node: str
    peer: str | None = None
    request_id: str | None = None


@dataclass(frozen=True)
class Delivery:
    request: Request
    time_ms: int
    request_path: tuple[str, ...]
    data_path: tuple[str, ...]

    @property
    def latency_ms(self) -> int:
        return self.time_ms - self.request.time_ms


@dataclass(frozen=True)
class SimulationResult:
    events: tuple[TraceEvent, ...]
    deliveries: tuple[Delivery, ...]


@dataclass(frozen=True)
class _Interest:
    content: str
    path: tuple[str, ...]
    request_id: str


@dataclass(frozen=True)
class _Data:
    content: str
    path: tuple[str, ...]
    request_ids: tuple[str, ...] = ()


def simulate(topology: IcnTopology, requests: Iterable[Request]) -> SimulationResult:
    """Replay a six-router trace from empty caches and return events and deliveries."""
    return _Simulation(topology).run(requests)


class _Simulation:
    def __init__(self, topology: IcnTopology):
        data_links = [
            (first, second)
            for first, second, link in topology.edges(data=True)
            if not link.get("peer_only", False)
        ]
        data_topology = topology.edge_subgraph(data_links)
        paths = nx.all_pairs_dijkstra_path(data_topology, weight="delay")
        self.model = NetworkModel(topology, {"name": "LRU"}, shortest_path=paths)
        self.view = NetworkView(self.model)
        self.receivers = topology.receivers()
        self.requests: dict[str, Request] = {}
        self.request_paths: dict[str, tuple[str, ...]] = {}
        # Each router records downstream interfaces, with request IDs for directly attached clients.
        self.pending: dict[tuple[str, str], dict[str, list[str]]] = {}
        self.queue: list[tuple[int, int, _Interest | _Data]] = []
        self.sequence = count()
        self.events: list[TraceEvent] = []
        self.deliveries: list[Delivery] = []

    def run(self, requests: Iterable[Request]) -> SimulationResult:
        for request in requests:
            if request.request_id in self.requests:
                raise ValueError(f"Duplicate request ID: {request.request_id}")
            if request.time_ms < 0:
                raise ValueError(f"Negative request time: {request.time_ms}")
            if request.client not in self.receivers:
                raise ValueError(f"Unknown client: {request.client}")
            if self.view.content_source(request.content) is None:
                raise ValueError(f"Unknown content: {request.content}")
            self.requests[request.request_id] = request
            self._schedule(
                request.time_ms,
                _Interest(request.content, (request.client,), request.request_id),
            )

        while self.queue:
            time_ms, _, packet = heappop(self.queue)
            if isinstance(packet, _Interest):
                self._receive_interest(time_ms, packet)
            else:
                self._receive_data(time_ms, packet)

        return SimulationResult(tuple(self.events), tuple(self.deliveries))

    def _schedule(self, time_ms: int, packet: _Interest | _Data) -> None:
        heappush(self.queue, (time_ms, next(self.sequence), packet))

    def _send(self, time_ms: int, packet: _Interest | _Data, target: str) -> None:
        node = packet.path[-1]
        if isinstance(packet, _Interest):
            self.events.append(
                TraceEvent(time_ms, "request_hop", packet.content, node, target, packet.request_id)
            )
        else:
            self.events.append(TraceEvent(time_ms, "data_hop", packet.content, node, target))
        self._schedule(
            time_ms + self.view.link_delay(node, target),
            replace(packet, path=(*packet.path, target)),
        )

    def _receive_interest(self, time_ms: int, interest: _Interest) -> None:
        node = interest.path[-1]
        content = interest.content
        request_id = interest.request_id
        origin = self.view.content_source(content)
        if node in self.receivers:
            self._send(time_ms, interest, self.view.shortest_path(node, origin)[1])
            return

        downstream = interest.path[-2]
        client_ids = (request_id,) if downstream in self.receivers else ()
        # This event loop owns the Icarus caches. The stock controller holds one session.
        if node == origin or self.model.cache[node].get(content):
            kind = "origin_fetch" if node == origin else "cache_hit"
            self.events.append(TraceEvent(time_ms, kind, content, node, request_id=request_id))
            self.request_paths[request_id] = interest.path
            self._send(time_ms, _Data(content, (node,), client_ids), downstream)
            return

        self.events.append(TraceEvent(time_ms, "cache_miss", content, node, request_id=request_id))
        key = (node, content)
        if key in self.pending:
            self.pending[key].setdefault(downstream, []).extend(client_ids)
            self.request_paths[request_id] = interest.path
            self.events.append(
                TraceEvent(time_ms, "pending_join", content, node, downstream, request_id)
            )
            return

        self.pending[key] = {downstream: list(client_ids)}
        self._send(time_ms, interest, self.view.shortest_path(node, origin)[1])

    def _receive_data(self, time_ms: int, data: _Data) -> None:
        node = data.path[-1]
        if node in self.receivers:
            for request_id in data.request_ids:
                self.deliveries.append(
                    Delivery(
                        self.requests[request_id],
                        time_ms,
                        self.request_paths[request_id],
                        data.path,
                    )
                )
                self.events.append(
                    TraceEvent(time_ms, "delivery", data.content, node, request_id=request_id)
                )
            return

        self.model.cache[node].put(data.content)
        downstream = self.pending.pop((node, data.content))
        for target, request_ids in downstream.items():
            self._send(time_ms, replace(data, request_ids=tuple(request_ids)), target)
