# Adaptive Multi-Node Content Caching Using Dynamic Priority Scoring and Network-Aware Cache Coordination

**Project proposal for approval · Enhanced LARC (E-LARC)**

We propose to implement the published LARC caching policy in a distributed network simulator and extend it with size-aware storage, adaptive scoring, and cooperation between neighboring routers. We will compare the two policies on the same networks and request traces.

**Research question**

When content sizes, demand, and link conditions vary, can routers reduce retrieval time and network traffic enough to justify exchanging information about cached copies?

[Approval questions](#project-approval-questions) · [Architecture](#proposed-architecture) · [Algorithm](#how-e-larc-would-work) · [Experiments](#experimental-design) · [Six-router demo](#six-router-demo) · [Roadmap](#implementation-roadmap) · [References](#references)

## Project approval questions

### 1. Why did we select this project and choose this base paper?

Suppose four campus departments download the same course materials. Keeping a popular lecture video in every department can reduce waiting time. Keeping four copies of a rarely used installer may waste space that could hold other files. A router must decide when a local copy is worth the space and when a nearby copy is good enough. The answer can change as a link becomes congested or a different course becomes popular.

We chose LARC because it tackles this decision across multiple routers and defines a scoring algorithm we can implement and evaluate. The paper's simulations use equal-sized objects and stationary popularity within each run. Section V identifies content size, link capacity, network state, and dynamic parameter tuning as future directions. Our project studies those directions while retaining distributed placement and replacement. [Base paper, Sections IV–V](documents/ieee_base_paper.pdf)

### 2. What did the base paper implement?

Khan et al. developed **Latency-Aware and Resource-Efficient Content-caching (LARC)** and evaluated it using Icarus, a Python simulator for information-centric networks. Users request content by name. Routers along the path can store copies and satisfy later requests.

1. **Forward the request.** A router checks its content store. If it has a copy, it returns it. Otherwise, it records the pending request and forwards it toward the source. Requests for the same pending content can share the returning data.
2. **Calculate the Content Access Score (CAS).** The score combines request frequency over an interval, free cache capacity relative to capacity along the shortest path, and a hop-distance ratio. These factors guide which routers should retain a copy.
3. **Decide whether to store a copy.** The paper describes selective admission for repeatedly requested content using a threshold. At a full cache, the router compares the incoming score with the lowest resident score and can replace that item.
4. **Update the score.** Hits raise the score toward one. Inactivity reduces it through multiplicative decay. This allows previously popular objects to lose priority as demand shifts.

The authors compared LARC with **PeNCache, PePC, and MINE** on GARR, GEANT, and Rocketfuel network topologies. Their simulation used 10,000 equal-sized objects, 300,000 warm-up requests, and 600,000 measured requests. They varied the concentration of popularity between runs. The reported maximum improvements were 9% in hit ratio, 3% in average latency, 3% in path stretch, and 4% in link load. These figures belong to the published experiments. [Base paper, Sections III–V, equations 6–8 and Algorithm 1](documents/ieee_base_paper.pdf)

### 3. How will our implementation differ from the base paper?

| Decision | Published LARC | Proposed E-LARC |
| --- | --- | --- |
| Where to cache | Routers make local decisions along a delivery path | Routers retain those decisions and consider nearby copies when deciding whether to replicate |
| Where to fetch | Requests follow a route toward the source and can hit an on-path cache | A router can also select a one-hop neighbor when it expects faster delivery |
| How to account for space | The model includes capacity constraints. The evaluation uses equal-sized objects | Routers enforce byte budgets, compare mixed-size objects, and can evict several to admit one |
| How to estimate retrieval cost | Hop distance contributes to CAS | Hop distance is combined with observed simulated delay, link capacity, and congestion |
| How to react to demand | Hits boost scores and inactivity decays them | Routers also detect changes in popularity and adjust the weights of scoring factors |
| How to evaluate | Stationary popularity within each simulation | Repeat the stationary scenario, then introduce scheduled changes in demand and link conditions |

### 4. What additional work will we do beyond the base paper?

- **Build a reproducible LARC baseline.** Implement the paper's placement, threshold, score updates, aging, and replacement logic. Document any assumptions needed to translate the published pseudocode into simulator events.
- **Extend the simulation model.** Track object sizes and free bytes at each node. Model transfer time and contention on capacity-limited links so that large transfers and congestion affect delivery.
- **Develop the adaptive policy.** Estimate trends from recent requests, including requests for uncached objects. Adjust weights using observations available to each router.
- **Add neighbor cooperation.** Exchange compact summaries of cached objects, choose among eligible sources, and account for stale information and control traffic.
- **Measure each extension separately.** Run intermediate versions to determine whether the gains come from storage decisions, adaptive weights, or cooperation.

### 5. What improvements do we expect over LARC, and how will we prove them?

| Proposed benefit | Controlled experiment | Evidence to look for |
| --- | --- | --- |
| Faster delivery during congestion | Reduce capacity on a busy link while keeping demand steady | Lower mean and 95th-percentile retrieval latency |
| Better use of limited storage | Replay requests for mixed-size files under equal byte budgets | Higher byte hit ratio and fewer bytes fetched from the origin |
| Faster response to demand changes | Switch the popular set at a known time | Shorter recovery time and fewer misses following the switch |
| More useful distribution of copies | Vary how much neighboring groups request the same content | Higher content diversity where useful, fewer origin requests, and lower total traffic including coordination |

The primary comparison is **E-LARC versus the LARC baseline under matched conditions**. A neighboring copy can save an origin fetch while adding hops. A summary exchange can cost more bandwidth than it saves. We will report those trade-offs and any regressions alongside improvements. The proposed benefits are hypotheses. Establishing originality also requires a wider review of cooperative and cost-aware caching research.

## Proposed architecture

![E-LARC components including the Icarus simulator, network topology, router internals and experiment monitoring](documents/architecture.svg)

[4K PNG](documents/architecture.png) · [Editable SVG](documents/architecture.svg)

## How E-LARC would work

### Adaptive scoring

Each router maintains recent request counts, last access times, object sizes, and observed retrieval costs. The initial design combines six normalized signals in a weighted sum. Cache availability constrains admission, and storage pressure influences the weights. The percentages below are starting values for pilot experiments.

| Signal | Normal conditions | Congested links | Storage pressure |
| --- | ---: | ---: | ---: |
| Request frequency | 25% | 15% | 20% |
| Recency with decay | 15% | 10% | 15% |
| Hop distance | 15% | 10% | 10% |
| Retrieval delay | 15% | 35% | 10% |
| Storage efficiency | 15% | 10% | 35% |
| Popularity trend | 15% | 20% | 10% |
| **Total** | **100%** | **100%** | **100%** |

Compare consecutive request windows to detect rising demand. Estimate network changes from observed transfer times for comparable sizes and recent link utilization. Smooth weight changes between windows and retain prior estimates when samples are sparse. Tune thresholds and window lengths on pilot traces, then freeze the adjustment rules for evaluation.

### Admission and eviction

1. Update demand history on every request. Serve a local hit immediately.
2. On a miss, retrieve the object from the selected source. Forward it to the requester even if it exceeds the node's entire cache capacity.
3. For an eligible object, check the admission threshold and available bytes. If space is short, select low-priority residents until their combined size covers the deficit.
4. Estimate whether the new copy saves more future retrieval time than the selected copies together, taking nearby alternatives into account. Commit the replacement only after the comparison succeeds.

For example, a router with 20 MB free needs 60 MB more to admit an 80 MB video. It could evict a 25 MB file and a 35 MB file. If both are frequently requested and expensive to replace, the router may serve the video without retaining it.

### Neighbor cooperation

Start with periodic one-hop summaries that expire after a fixed interval. Limit each peer lookup to one hop, then fall back to the ordinary upstream path if it fails. Record lookup delay, stale advertisements, summary bytes, and any extra data hops. Vary the update interval to measure the cost of keeping summaries current.

## Experimental design

### Baselines and fair comparisons

1. **Validate the published setting.** Start with equal-sized objects and stationary Zipf requests. Check CAS calculations, hit boosts, score decay, admission thresholds, and replacement against hand-worked examples. Target GARR, GEANT, and Rocketfuel for the larger runs and document the topology versions and any deviations from the paper.
2. **Extend the workload carefully.** For mixed sizes, use a separately labeled **LARC byte-budget adaptation** that repeats lowest-score replacement until the object fits and skips oversized objects. Document this extension and keep the original equal-size results separate.
3. **Isolate the effects.** Compare the baseline with size-aware scoring at fixed weights, adaptive scoring without peer exchanges, and full E-LARC. Also run full E-LARC with fixed weights to isolate adaptation under cooperation. Use FIFO, LRU, LFU, and GDSF as additional reference policies.
4. **Match the runs.** Replay identical seeded requests, client locations, object sizes, link changes, capacities, initial states, and warm-up periods. Use separate tuning and evaluation traces. Repeat principal comparisons across seeds and report paired differences with confidence intervals.

### Measurements

| Metric | What we will record |
| --- | --- |
| Cache hit ratio | Fraction of requests served by any cache, broken down by local, neighbor, and upstream hits |
| Retrieval latency | Simulated time from request to complete delivery, including lookup and transfer delays |
| Path stretch | Request hops traveled divided by shortest-path hops from requester to origin |
| Link load | Traffic carried per link over time, with request, data, and coordination traffic identified separately |
| Byte hit ratio and origin traffic | Share of requested bytes delivered from caches and total bytes fetched from the origin |
| Diversity and replication | Number of distinct cached objects and copies per object across routers |
| Recovery time | Time after a scheduled change to reach a predefined rolling performance target, recording runs that never recover |
| Overhead | Control messages and bytes, router metadata size, simulator CPU time and peak memory |

Use the paper's metric definitions for replication runs and document any differences in traffic accounting. Report simulator resource usage separately from simulated network performance.

## Six-router demo

Run from the repository root with Python 3.12. The environment was verified with Python 3.12.3. Git is required to install the Icarus revision pinned in `requirements.lock`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
PYTHONPATH=src python -m elarc.demo
```

The demo uses Icarus topology and object-count LRU caches. Requests follow the upstream path and each router checks its own cache. On a miss, the router records downstream waiters, forwards the first request, and sends returning data once per waiting interface. All times are simulated with fixed one-way delays of 1 ms from client to edge, 2 ms from edge to core, and 5 ms from core to origin.

| Request | Serving node | Request / data hops | Delivery time | Latency |
| --- | --- | ---: | ---: | ---: |
| `r1` · Client 1 requests A | Origin | 3 / 3 | 16 ms | 16 ms |
| `r2` · Client 1 requests A again | Edge 1 | 1 / 1 | 22 ms | 2 ms |
| `r3` · Client 1 requests B | Origin | 3 / 3 | 56 ms | 16 ms |
| `r4` · Client 2 joins the fetch for B | Origin, via Core 1's pending entry | 2 / 3 | 56 ms | 15 ms |

The trace reports the request and data hops separately. For B, the second request stops at Core 1 at 44 ms. The shared upstream request and the returning data each cross the origin link once. Run `PYTHONPATH=src python -m unittest discover -s tests -v` to verify the trace and the topology.

### Simulator extensions for later phases

- **Byte budgets.** Replace object-count LRU storage with per-object sizes and per-router used bytes. Plan all evictions before committing a new admission.
- **Link contention.** Extend the event scheduler with per-link bandwidth, transfer sizes, and a queue or sharing rule so simultaneous transfers affect arrival times.
- **Peer messages.** Use the topology's peer adjacencies to schedule summaries, one-hop lookups, and replies. Model expiration, upstream fallback, and control traffic explicitly. Phase 1 routes interests on upstream links and reserves edge peer links for these later messages.

## Implementation roadmap

The following eight-week schedule is a planning estimate after approval. The first milestone will establish whether Icarus needs extensions for byte accounting, capacity-limited transfers, or peer messages.

| Week | Work | Deliverable |
| --- | --- | --- |
| 1 | Review related work, inspect Icarus and topology inputs, and verify the simulation model | Feasibility notes and a small routed network |
| 2 | Implement distributed LARC from the paper | Validated score and forwarding traces |
| 3 | Add byte budgets, mixed-size workloads, and comparison policies | Deterministic capacity and eviction tests |
| 4 | Model link capacity, congestion, and changing demand | Reproducible scenarios with scheduled changes |
| 5 | Build fixed and adaptive scoring variants | Weight histories and admission decisions |
| 6 | Add one-hop cooperation, event logging, and pilot runs | Working E-LARC and measured coordination cost |
| 7 | Run matched experiments and analyze results | Comparison tables, plots, and uncertainty estimates |
| 8 | Prepare the dashboard, report, and presentation | Reproducible run instructions and live demonstration |

**Proposed tools.** Python and Icarus for simulation, NetworkX for topology and routing, NumPy for workload generation, and pandas and Matplotlib for analysis. FastAPI and Chart.js are options for a dashboard. A separate HTTP demonstration and machine-learning-based prediction are optional follow-up work.

### Verification and demonstration

Use the six-router example to trace a local hit, a successful peer fetch, a stale summary followed by an upstream fetch, and a multi-object eviction. Check that every cache respects its byte limit, peer lookups terminate, and the traffic totals include control messages. Replay the same demand shift and bottleneck under both LARC and E-LARC, then show the effect on latency, hits, and link load.

## References

- Y. Khan, R. N. B. Rais, O. Khalid, and I. A. Khan, *A Latency-Aware and Resource-Efficient Content Caching Scheme for Content-Centric Networks*, IEEE Access, vol. 13, pp. 139650–139664, 2025. [Base paper](documents/ieee_base_paper.pdf) · [DOI](https://doi.org/10.1109/ACCESS.2025.3596376)
- [Earlier project proposal](documents/Resource_Efficient_Content_Caching_Revised.pdf) covering the initial single-cache HTTP design. This README describes the revised distributed scope.
