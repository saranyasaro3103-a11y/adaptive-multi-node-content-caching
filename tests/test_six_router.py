import unittest

from elarc.demo import run_demo
from elarc.network.topology import six_router_topology
from elarc.simulation.engine import Request, TraceEvent, simulate


class SixRouterTest(unittest.TestCase):
    def test_topology_serves_all_four_client_groups(self):
        topology = six_router_topology(("A",))
        self.assertEqual(
            topology.cache_nodes(),
            {"edge-1": 2, "edge-2": 2, "edge-3": 2, "edge-4": 2, "core-1": 2, "core-2": 2},
        )
        self.assertEqual(topology.sources(), {"origin"})
        self.assertTrue(topology.has_edge("core-1", "core-2"))
        for number in range(1, 4):
            self.assertTrue(topology[f"edge-{number}"][f"edge-{number + 1}"]["peer_only"])

        for number in range(1, 5):
            client = f"client-{number}"
            result = simulate(topology, [Request("r", 0, client, "A")])
            self.assertEqual(
                result.deliveries[0].request_path,
                (client, f"edge-{number}", f"core-{(number - 1) // 2 + 1}", "origin"),
            )

    def test_origin_fetch_and_later_edge_hit(self):
        result = run_demo()
        first, later = result.deliveries[:2]
        self.assertEqual(first.request_path, ("client-1", "edge-1", "core-1", "origin"))
        self.assertEqual(first.data_path, tuple(reversed(first.request_path)))
        self.assertEqual((first.time_ms, first.latency_ms), (16, 16))
        self.assertEqual(later.request_path, ("client-1", "edge-1"))
        self.assertEqual(later.data_path, ("edge-1", "client-1"))
        self.assertEqual((later.time_ms, later.latency_ms), (22, 2))
        fetches = [event for event in result.events if event.kind == "origin_fetch"]
        self.assertEqual([event.request_id for event in fetches if event.content == "A"], ["r1"])
        self.assertIn(TraceEvent(21, "cache_hit", "A", "edge-1", request_id="r2"), result.events)

    def test_overlapping_requests_share_both_directions_of_the_origin_link(self):
        result = run_demo()
        events = [event for event in result.events if event.content == "B"]
        self.assertEqual(
            [event for event in events if event.kind in {"pending_join", "origin_fetch"}],
            [
                TraceEvent(44, "pending_join", "B", "core-1", "edge-2", "r4"),
                TraceEvent(48, "origin_fetch", "B", "origin", request_id="r3"),
            ],
        )
        origin_link_hops = [
            (event.kind, event.node, event.peer)
            for event in events
            if event.kind.endswith("_hop") and "origin" in (event.node, event.peer)
        ]
        self.assertEqual(
            origin_link_hops,
            [("request_hop", "core-1", "origin"), ("data_hop", "origin", "core-1")],
        )
        first, second = result.deliveries[2:]
        self.assertEqual((first.request.request_id, second.request.request_id), ("r3", "r4"))
        self.assertEqual(second.request_path, ("client-2", "edge-2", "core-1"))
        self.assertEqual(first.data_path, ("origin", "core-1", "edge-1", "client-1"))
        self.assertEqual(second.data_path, ("origin", "core-1", "edge-2", "client-2"))
        self.assertEqual((first.time_ms, first.latency_ms), (56, 16))
        self.assertEqual((second.time_ms, second.latency_ms), (56, 15))
        self.assertEqual(result, run_demo())

    def test_core_cache_can_serve_another_edge(self):
        result = simulate(
            six_router_topology(("A",)),
            [Request("first", 0, "client-1", "A"), Request("later", 20, "client-2", "A")],
        )
        self.assertEqual(result.deliveries[1].data_path, ("core-1", "edge-2", "client-2"))
        self.assertEqual(result.deliveries[1].latency_ms, 6)

    def test_multiple_waiters_on_one_client_link_are_delivered_once_each(self):
        result = simulate(
            six_router_topology(("A",)),
            [Request(str(time_ms), time_ms, "client-1", "A") for time_ms in (0, 1, 20)],
        )
        self.assertEqual(
            [(delivery.request.request_id, delivery.time_ms) for delivery in result.deliveries],
            [("0", 16), ("1", 16), ("20", 22)],
        )
        self.assertEqual(
            [
                event.time_ms
                for event in result.events
                if event.kind == "data_hop" and event.peer == "client-1"
            ],
            [15, 21],
        )
