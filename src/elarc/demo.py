"""Run the deterministic FYP-6 forwarding trace."""

from elarc.network.topology import six_router_topology
from elarc.simulation.engine import Request, SimulationResult, simulate


def run_demo() -> SimulationResult:
    topology = six_router_topology(("A", "B"))
    requests = (
        Request("r1", 0, "client-1", "A"),
        Request("r2", 20, "client-1", "A"),
        Request("r3", 40, "client-1", "B"),
        Request("r4", 41, "client-2", "B"),
    )
    return simulate(topology, requests)


def main() -> None:
    result = run_demo()
    print("Network events (simulated time)")
    for event in result.events:
        location = event.node
        if event.peer is not None:
            arrow = "<-" if event.kind == "pending_join" else "->"
            location = f"{event.node} {arrow} {event.peer}"
        request = f" [{event.request_id}]" if event.request_id is not None else ""
        print(f"{event.time_ms:>3} ms  {event.kind:<12} {event.content}  {location}{request}")

    print("\nClient deliveries")
    for delivery in result.deliveries:
        request = delivery.request
        print(
            f"{request.request_id}  {request.client}  {request.content}  "
            f"served by {delivery.data_path[0]}  "
            f"sent {request.time_ms} ms  delivered {delivery.time_ms} ms  "
            f"latency {delivery.latency_ms} ms"
        )
        for label, path in (("Request", delivery.request_path), ("Data", delivery.data_path)):
            print(f"  {label} hops {len(path) - 1}  {' -> '.join(path)}")


if __name__ == "__main__":
    main()
