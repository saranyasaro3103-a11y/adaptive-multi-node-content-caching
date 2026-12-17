"""The six-router topology from the E-LARC architecture guide."""

from collections.abc import Iterable

import fnss
from icarus.scenarios.topology import IcnTopology


def six_router_topology(contents: Iterable[str], cache_size: int = 2) -> IcnTopology:
    """Build an Icarus topology with fixed link delays in milliseconds."""
    if cache_size < 1:
        raise ValueError("Router cache size must be at least one object")

    topology = IcnTopology()
    cores = ("core-1", "core-2")
    edges = tuple(f"edge-{number}" for number in range(1, 5))
    routers = (*cores, *edges)
    topology.graph["delay_unit"] = "ms"
    topology.graph["icr_candidates"] = set(routers)
    topology.add_nodes_from((*routers, "origin"))
    fnss.add_stack(topology, "origin", "source", {"contents": set(contents)})

    for router in routers:
        fnss.add_stack(topology, router, "router", {"cache_size": cache_size})

    for number, edge in enumerate(edges, start=1):
        client = f"client-{number}"
        topology.add_edge(client, edge, delay=1, type="internal")
        fnss.add_stack(topology, client, "receiver")
        topology.add_edge(edge, cores[(number - 1) // 2], delay=2, type="internal")

    for core in cores:
        topology.add_edge(core, "origin", delay=5, type="external")
    topology.add_edge(*cores, delay=3, type="internal", peer=True)

    for first, second in zip(edges, edges[1:]):
        topology.add_edge(
            first, second, delay=2, type="internal", peer=True, peer_only=True
        )

    return topology
