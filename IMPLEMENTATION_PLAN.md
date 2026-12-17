# Project Implementation Plan

## Adaptive Multi-Node Content Caching Using Dynamic Priority Scoring and Network-Aware Cache Coordination

**Proposed algorithm — Enhanced LARC (E-LARC)**


I went through the four other chats in this project, the earlier implementation-plan conversation linked from them, and the following documents.

- [README.md](README.md)
- [IEEE Base Paper](documents/ieee_base_paper.pdf)
- [E-LARC Architecture Guide](documents/E-LARC-Architecture-Guide.pdf)
- [Architecture Diagram](documents/architecture.svg)
- [Updated Zeroth Review PPT](documents/Zeroth_Review%20SARANYA%20-%20E-LARC.pptx)

I excluded both files you mentioned.

The most important decision from our previous discussions was the panel's requirement that **our implementation should retain the complexity of the base paper and extend it further.**

The project currently contains documentation and architecture designs. Implementation hasn't started yet.

---

# 1. Project overview

We will develop a distributed content caching simulation where multiple interconnected routers independently decide which content to store, which content to remove, and where to retrieve requested content from.

We will implement the original LARC algorithm described in the IEEE base paper and develop our enhanced version within the same simulation environment.

We will then experimentally evaluate whether our enhancements improve performance under different network conditions.

### Core deliverables

- A distributed network simulation environment.
- Original LARC algorithm implementation.
- Four additional baseline caching algorithms.
- Enhanced LARC algorithm implementation.
- Dynamic network and workload simulation.
- Cooperative caching between routers.
- Performance monitoring and visualization dashboard.
- Automated comparative experiments.
- Experimental results and research documentation.

---

# 2. Implementation scope

| Feature | Base paper | Our implementation |
|---|---|---|
| Distributed network | Yes | Yes |
| Multiple caching routers | Yes | Yes |
| Content placement | Yes | Yes |
| Content replacement | Yes | Yes |
| Request frequency | Yes | Yes |
| Score decay | Yes | Yes |
| Hop-aware caching | Yes | Yes |
| Variable-sized content evaluation | No | Yes |
| Multi-object eviction | No | Yes |
| Dynamic scoring weights | No | Yes |
| Changing popularity within a run | No | Yes |
| Congestion-aware decisions | Limited | Yes |
| Link capacity modelling | Future work | Yes |
| Neighbor cache coordination | No explicit peer exchange | Yes |
| Alternative content source selection | On-path | On-path and neighboring routers |
| Coordination overhead analysis | No | Yes |
| Interactive dashboard | — | Yes |

The original paper already implements distributed, latency-aware caching. Our contribution will be the combination of adaptive scoring, variable-sized storage management, network monitoring and cooperative retrieval.

---

# 3. Technology stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| Icarus | Information-centric network simulation |
| NetworkX | Network topology and routing |
| NumPy | Workload and probability generation |
| pandas | Experimental data processing |
| SciPy | Statistical analysis |
| Matplotlib / Seaborn | Research graphs |
| FastAPI | Dashboard backend |
| React + Vite | Dashboard frontend |
| Chart.js | Performance charts |
| Cytoscape.js | Interactive network visualization |
| SQLite | Experiment configuration and summaries |
| Parquet / CSV | Experimental results |
| pytest | Automated testing |
| Git | Version control |

### Hardware requirements

The entire project can be developed and demonstrated on a laptop or desktop.

We will simulate routers, clients, network links and content transfers in software. Physical networking equipment, multiple computers and cloud infrastructure are unnecessary.

I recommend retaining Icarus as the primary simulator because the base paper uses it. Its compatibility and extension requirements should be established in the first implementation phase.

---

# 4. System architecture

We will follow the architecture already prepared for the project.

![E-LARC Architecture](documents/architecture.png)

The implementation will consist of nine major modules.

| Module | Responsibility |
|---|---|
| 1. Simulation engine | Controls simulated time, events and experiments |
| 2. Network topology | Creates routers, clients, origins and connections |
| 3. Workload generator | Generates content and user requests |
| 4. Router and cache management | Handles forwarding, storage and replacement |
| 5. Baseline algorithms | Implements LARC, FIFO, LRU, LFU and GDSF |
| 6. Adaptive scoring engine | Calculates E-LARC priority scores |
| 7. Network monitoring | Measures congestion, delay and utilization |
| 8. Cooperative caching | Enables neighboring routers to exchange information |
| 9. Analytics and dashboard | Collects results and visualizes performance |

---

# 5. Proposed project folder structure

```text
content-caching/
│
├── README.md
├── pyproject.toml
├── documents/
│
├── configs/
│   ├── default.yaml
│   ├── larc.yaml
│   ├── elarc.yaml
│   ├── topologies/
│   └── experiments/
│
├── src/
│   └── elarc/
│       │
│       ├── simulation/
│       │   ├── engine.py
│       │   ├── icarus_adapter.py
│       │   ├── events.py
│       │   └── runner.py
│       │
│       ├── network/
│       │   ├── topology.py
│       │   ├── router.py
│       │   ├── routing.py
│       │   ├── link.py
│       │   └── origin.py
│       │
│       ├── workload/
│       │   ├── catalogue.py
│       │   ├── generator.py
│       │   ├── popularity.py
│       │   └── traces.py
│       │
│       ├── cache/
│       │   ├── store.py
│       │   ├── metadata.py
│       │   ├── admission.py
│       │   └── eviction.py
│       │
│       ├── policies/
│       │   ├── base.py
│       │   ├── fifo.py
│       │   ├── lru.py
│       │   ├── lfu.py
│       │   ├── gdsf.py
│       │   ├── larc.py
│       │   └── elarc.py
│       │
│       ├── scoring/
│       │   ├── features.py
│       │   ├── normalization.py
│       │   ├── adaptive_weights.py
│       │   └── priority.py
│       │
│       ├── monitoring/
│       │   ├── congestion.py
│       │   ├── telemetry.py
│       │   └── demand.py
│       │
│       ├── cooperation/
│       │   ├── summaries.py
│       │   ├── discovery.py
│       │   └── source_selection.py
│       │
│       └── metrics/
│           ├── collector.py
│           ├── performance.py
│           └── exporter.py
│
├── experiments/
│   ├── run_experiments.py
│   ├── compare.py
│   └── generate_graphs.py
│
├── dashboard/
│   ├── backend/
│   └── frontend/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── scenarios/
│
├── data/
│   ├── topologies/
│   ├── catalogues/
│   └── traces/
│
└── results/
    ├── experiments/
    ├── graphs/
    └── reports/
```

This structure separates the experimental algorithms from the simulator, making it easier to test policies independently.

---

# 6. Detailed implementation phases

## Phase 1 — Simulation environment and network topology

**Estimated duration — Week 1**

### Objective

Build the network environment in which all caching algorithms will operate.

### 6.1 Set up Icarus

- Establish a compatible Python environment.
- Install and pin simulator dependencies.
- Execute an existing simulation.
- Understand the simulator's strategy, cache and metrics interfaces.
- Identify where extensions are required.

Specifically investigate support for byte-based storage, concurrent transfers, scheduled network changes and peer communication.

### 6.2 Create the initial network

Start with the six-router architecture from our documentation.

```text
                    Content Origin
                    /            \
                Core 1 -------- Core 2
                /    \          /    \
             Edge 1  Edge 2  Edge 3  Edge 4
                |      |        |      |
             Users 1 Users 2 Users 3 Users 4
```

Add explicit peer links between neighboring edge routers as shown in the architecture.

Each router will have its own cache, request history, routing information and monitoring state.

### 6.3 Implement basic forwarding

A request should follow this sequence.

1. A client requests a named object.
2. The edge router checks its cache.
3. On a miss, the request travels toward the origin.
4. An intermediate router may satisfy the request.
5. Otherwise, the origin provides the content.
6. The content returns along the delivery path.
7. Each eligible router independently decides whether to store it.

Implement pending-request tracking so that concurrent requests for the same object can share an upstream retrieval.

### Phase completion criteria

- Requests successfully travel through multiple routers.
- Content returns to the correct clients.
- Cache hits and misses are recorded.
- Simulated latency and hop counts are available.
- Identical seeds reproduce identical request traces.

---

## Phase 2 — Content catalogue and workload generation

**Estimated duration — Week 1–2**

### Objective

Create realistic and reproducible demand patterns.

### 6.4 Content catalogue

Each content object will have metadata similar to the following.

```python
Content(
    content_id=101,
    name="lecture_101",
    size_bytes=52428800,
    origin_id="origin_1",
    popularity_rank=15
)
```

We will maintain two workload categories.

#### A. Base paper workload

| Parameter | Configuration |
|---|---|
| Total objects | 10,000 |
| Object size | Uniform, one memory unit |
| Request distribution | Stationary Zipf |
| Popularity parameter | 0.6, 0.8, 1.0 |
| Request arrival | Poisson |
| Average arrival rate | 1 request/second |
| Warm-up requests | 300,000 |
| Measured requests | 600,000 |
| Internal link delay | 2 ms |
| External link delay | 34 ms |

These are drawn from the IEEE paper's simulation description.

#### B. Enhanced workload

Proposed initial content categories for pilot experiments.

| Content type | Size range |
|---|---:|
| Small documents | 10 KB–100 KB |
| Images | 100 KB–2 MB |
| Large documents | 2–10 MB |
| Audio files | 5–20 MB |
| Videos | 20–200 MB |
| Software packages | 100–500 MB |

The simulator only needs metadata and object sizes. We don't need to download thousands of real files.

### 6.5 Dynamic workload generation

Implement multiple demand patterns.

- Stationary popularity.
- Gradual popularity changes.
- Sudden popularity shifts.
- Flash crowds.
- Region-specific demand.
- Increasing request rates.

For example, one group of users may initially request programming tutorials and later switch to database tutorials.

This allows us to measure how quickly each algorithm responds to changing demand.

### Phase completion criteria

Generated catalogues and request traces can be saved and replayed identically across all algorithms.

---

## Phase 3 — Original LARC implementation

**Estimated duration — Week 2**

This is one of the most important phases because our entire research comparison depends on a credible implementation of the base paper.

### 6.6 Implement Content Access Score

Implement equations 6, 7 and 8 from Section III of the IEEE paper.

LARC considers the following factors.

- Request frequency.
- Available cache capacity.
- Total cache capacity along the shortest path.
- Distance to the original content source.
- Distance travelled from the serving node.
- Time interval.
- Score decay.

### 6.7 Implement LARC operations

| Operation | Implementation |
|---|---|
| Request arrival | Update frequency statistics |
| Cache hit | Return content and reinforce its score |
| Cache miss | Forward toward the origin |
| Content arrival | Calculate admission score |
| Available space | Apply admission threshold |
| Full cache | Compare incoming score with minimum resident score |
| Inactivity | Apply score decay |
| Replacement | Remove the selected resident and admit the incoming object |

The hit reinforcement rule is expressed as

\[
CAS_{new}=CAS_{old}+(1-CAS_{old})\beta
\]

The inactivity decay rule follows

\[
CAS_{new}=CAS_{old}\gamma^k
\]

### Important issue identified in the base paper

Equation 6 uses available cache capacity as a scoring factor. When the cache is completely full, this can lead to a zero incoming score, while Algorithm 1 separately describes replacement at a full cache.

We should explicitly investigate and document this ambiguity.

I recommend implementing a literal interpretation first, followed by a separately documented interpretation for sensitivity testing if necessary. We should avoid silently changing the original algorithm.

### Phase completion criteria

- Scores match hand-calculated examples.
- Threshold admission works correctly.
- Cache hits update scores correctly.
- Inactive content loses priority.
- Replacement decisions can be traced.
- Assumptions and deviations from the paper are documented.

---

## Phase 4 — Other baseline algorithms and byte-based storage

**Estimated duration — Week 3**

### 6.8 Implement comparison algorithms

| Algorithm | Replacement decision |
|---|---|
| FIFO | Remove the earliest inserted object |
| LRU | Remove the least recently accessed object |
| LFU | Remove the least frequently accessed object |
| GDSF | Consider retrieval cost, size, frequency and aging |
| LARC | Use the original Content Access Score |
| E-LARC | Use our enhanced adaptive priority score |

All algorithms should use a common interface and the same simulation environment.

### 6.9 Implement byte-based cache management

Each router will maintain information such as

```python
CacheStore(
    capacity_bytes=500_000_000,
    used_bytes=420_000_000,
    free_bytes=80_000_000
)
```

Features will include

- Variable-sized object storage.
- Available capacity calculation.
- Multiple-object eviction.
- Oversized-object handling.
- Object metadata management.
- Storage utilization tracking.

### 6.10 Multi-object eviction

Consider the example from our architecture guide.

| Parameter | Value |
|---|---:|
| Incoming video | 80 MB |
| Available space | 20 MB |
| Additional space required | 60 MB |
| Candidate A | 25 MB |
| Candidate B | 35 MB |

The algorithm identifies both candidates before removing anything.

If storing the incoming object is beneficial, both candidates are evicted and the new content is admitted. Otherwise, the cache retains its existing objects.

For fair mixed-size comparisons, we will also implement a separately labelled LARC byte-budget adaptation.

### Phase completion criteria

- Cache usage never exceeds its capacity.
- Objects larger than the entire cache are delivered without being stored.
- Multiple objects can be evicted safely.
- Rejected admissions leave existing cache contents unchanged.
- All policies operate under identical storage budgets.

---

## Phase 5 — Network monitoring and congestion modelling

**Estimated duration — Week 4**

### Objective

Enable caching decisions to account for actual simulated network conditions.

### 6.11 Link modelling

Each network connection will maintain

- Bandwidth capacity.
- Propagation delay.
- Active transfers.
- Traffic volume.
- Link utilization.
- Queueing delay.

The transmission time of a content object can initially be modelled as

\[
T_{transmission}=\frac{8\times Size_{bytes}}{Bandwidth_{bps}}
\]

Total link delay includes propagation, transmission and queueing time.

### Example

Consider retrieving a 10 MB object.

| Link bandwidth | Transmission time without contention |
|---|---:|
| 100 Mbps | 0.8 seconds |
| 50 Mbps | 1.6 seconds |
| 10 Mbps | 8 seconds |

This illustrates why hop distance alone may provide an incomplete estimate of retrieval cost.

### 6.12 Dynamic network conditions

Implement scheduled events that can change the network during a simulation.

| Simulation time | Event |
|---|---|
| 0–300 seconds | Normal network conditions |
| 300 seconds | Reduce upstream bandwidth |
| 500 seconds | Increase request arrival rate |
| 700 seconds | Restore original bandwidth |
| 900 seconds | Change popular content set |

These are proposed demonstration settings. Controlled experiments will change individual variables separately.

### Phase completion criteria

- Large transfers take longer than small transfers.
- Concurrent transfers produce measurable contention.
- Bandwidth changes affect retrieval latency.
- Routers maintain local observations of network conditions.

---

# 7. Phase 6 — Enhanced LARC algorithm

**Estimated duration — Week 5**

This is the primary algorithmic contribution of our project.

## 7.1 Dynamic priority scoring

E-LARC will calculate a priority score using six normalized factors.

\[
P(c)=w_fF(c)+w_rR(c)+w_hH(c)+w_dD(c)+w_sS(c)+w_tT(c)
\]

Where

| Symbol | Factor | Purpose |
|---|---|---|
| \(F\) | Frequency | Identify frequently requested content |
| \(R\) | Recency | Prioritize recently accessed content |
| \(H\) | Hop distance | Account for retrieval distance |
| \(D\) | Retrieval delay | Prioritize expensive retrievals |
| \(S\) | Storage efficiency | Account for limited cache capacity |
| \(T\) | Popularity trend | Detect rising or falling demand |

Every factor will be normalized to a range of zero to one.

The weights will also sum to one.

### Initial feature calculations

| Factor | Proposed calculation |
|---|---|
| Frequency | Recent request count normalized against observed demand |
| Recency | Exponential decay based on time since last request |
| Hop distance | Retrieval hops divided by a configured reference distance, capped at one |
| Retrieval delay | Smoothed retrieval time normalized against a reference delay |
| Storage efficiency | Inverse size-based score relative to cache capacity |
| Popularity trend | Normalized difference between consecutive demand windows |

These calculations are proposed starting definitions that must be validated during pilot experiments.

## 7.2 Adaptive weight adjustment

We will use the initial weights already proposed in our README.

| Factor | Normal conditions | Congestion | Storage pressure |
|---|---:|---:|---:|
| Frequency | 25% | 15% | 20% |
| Recency | 15% | 10% | 15% |
| Hop distance | 15% | 10% | 10% |
| Retrieval delay | 15% | 35% | 10% |
| Storage efficiency | 15% | 10% | 35% |
| Popularity trend | 15% | 20% | 10% |
| **Total** | **100%** | **100%** | **100%** |

### Proposed initial adaptation rules

| Condition | Action |
|---|---|
| Normal operation | Use default weights |
| Sustained link utilization above 80% | Increase retrieval-delay importance |
| Cache occupancy above 90% | Increase storage-efficiency importance |
| Rapid change in popularity | Increase sensitivity to recent demand |
| Multiple conditions | Blend applicable weight profiles and normalize |

The thresholds are pilot parameters. We will smooth changes between observation windows to prevent frequent fluctuations.

## 7.3 Popularity trend detection

Each router will maintain demand statistics for cached and uncached objects.

Example for two consecutive observation windows.

| Content | Previous requests | Current requests | Trend |
|---|---:|---:|---|
| A | 100 | 20 | Falling |
| B | 10 | 150 | Rising |
| C | 80 | 85 | Stable |
| D | 0 | 60 | Newly popular |

This helps routers identify emerging demand before traditional long-term frequency counts become dominant.

## 7.4 Benefit-based admission and eviction

A high priority score alone may be insufficient to justify evicting several useful objects.

I propose estimating the benefit of retaining a copy as

\[
Benefit(c)=\widehat{Requests}(c)
\times
\max(0,T_{alternative}(c)-T_{local}(c))
\]

This estimates the future retrieval time saved by keeping the object locally over a common prediction window.

When multiple evictions are required, admit the new object only if it passes the priority threshold and

\[
Benefit(new)>\sum_{i\in victims}Benefit(i)
\]

A nearby cached copy will reduce the estimated cost of retrieving the object again, influencing whether another local copy is worthwhile.

This formula is a proposed implementation of the admission principle explained in our architecture guide.

---

# 8. Phase 7 — Cooperative caching

**Estimated duration — Week 6**

This is the second major contribution of our project.

## 8.1 Neighbor cache summaries

Each router periodically informs eligible neighboring routers about its cached content.

Example summary.

```json
{
  "router_id": "edge_2",
  "timestamp": 120,
  "content_ids": [12, 45, 78, 102],
  "expires_at": 140
}
```

Initially, use explicit content ID lists. Compact representations such as Bloom filters can be evaluated later if summary sizes become significant.

## 8.2 Intelligent source selection

When a local cache miss occurs, a router compares available retrieval options.

| Source | Estimated retrieval time |
|---|---:|
| Neighbor Edge 2 | 15 ms |
| Neighbor Edge 3 | 42 ms |
| Upstream route | 105 ms |

The router selects Edge 2 if its advertisement is valid and the expected retrieval benefit justifies the lookup.

Source selection must use information available to the router at that moment. It must never inspect the simulator's global cache state to obtain perfect knowledge.

## 8.3 Stale information handling

A neighboring router may have evicted content after advertising it.

In such situations

1. The requesting router attempts the peer retrieval.
2. The peer reports that the content is unavailable.
3. The requesting router invalidates the stale entry.
4. The request continues toward the origin.
5. The extra delay and traffic are recorded.

Peer retrieval will initially be restricted to one hop to prevent forwarding loops.

## 8.4 Coordination overhead

We will measure

- Number of summary messages.
- Total summary bytes.
- Peer lookup requests.
- Successful peer retrievals.
- Failed peer lookups.
- Additional retrieval delays.
- Total traffic saved after including coordination costs.

This is particularly important for defending the usefulness of our cooperative caching approach.

---

# 9. Complete E-LARC request flow

The following pseudocode represents the proposed integrated algorithm.

```text
ON REQUEST(content):

    Update local demand history

    IF content exists in local cache:
        Update access statistics
        Update priority score
        Return content
        Record local cache hit

    ELSE:
        Check pending requests

        IF retrieval already pending:
            Register waiting requester
            Stop duplicate retrieval

        Identify eligible neighboring caches
        Estimate peer and upstream retrieval costs

        IF a beneficial peer is available:
            Request content from peer

            IF peer retrieval fails:
                Forward request upstream
        ELSE:
            Forward request upstream


ON CONTENT ARRIVAL(content):

    Update retrieval cost observations
    Deliver content to waiting requesters

    IF content exceeds cache capacity:
        Skip storage

    Calculate normalized scoring factors
    Calculate adaptive priority score

    IF admission threshold is not satisfied:
        Skip storage

    IF sufficient space is available:
        Store content

    ELSE:
        Identify low-priority eviction candidates
        Calculate combined eviction cost
        Calculate incoming content benefit

        IF incoming benefit exceeds eviction cost:
            Commit evictions
            Store incoming content

    Record caching decisions


ON PERIODIC TIMER:

    Update demand windows
    Update network measurements
    Adjust scoring weights
    Age inactive content scores
    Remove expired peer information
    Exchange cache summaries
    Export monitoring statistics
```

---

# 10. Phase 8 — Performance monitoring and dashboard

**Estimated duration — Week 6–8**

I recommend building a web-based dashboard that allows the panel to see how caching decisions change during a simulation.

## Dashboard page 1 — Simulation configuration

Allow users to select

- Caching algorithm.
- Network topology.
- Number of content objects.
- Cache capacity.
- Request arrival rate.
- Popularity distribution.
- Content size distribution.
- Network bandwidth.
- Simulation duration.
- Random seed.
- Congestion and demand-change scenarios.

## Dashboard page 2 — Network visualization

Display the simulated network interactively.

- Client requests.
- Router connections.
- Cache hits and misses.
- Content return paths.
- Neighbor retrievals.
- Congested links.
- Router storage utilization.

Selecting a router should reveal its internal cache state.

## Dashboard page 3 — Router inspection

| Content | Size | Requests | Priority | Status |
|---|---:|---:|---:|---|
| Video 101 | 50 MB | 125 | 0.91 | Cached |
| Image 204 | 2 MB | 80 | 0.78 | Cached |
| Document 22 | 1 MB | 45 | 0.65 | Cached |
| Video 305 | 80 MB | 4 | 0.18 | Eviction candidate |

The dashboard should explain why a particular object was admitted, rejected or evicted.

## Dashboard page 4 — Algorithm comparison

Display graphs for

- Cache hit ratio.
- Byte hit ratio.
- Average retrieval latency.
- 95th-percentile latency.
- Origin traffic.
- Link load.
- Path stretch.
- Content diversity.
- Coordination overhead.

## Dashboard page 5 — Adaptive scoring

Display how the six algorithm weights change over time.

For example, when an upstream link becomes congested, the retrieval-delay weight should increase.

## Dashboard page 6 — Experiment history

- Saved simulation results.
- Previous experiment configurations.
- Side-by-side algorithm comparisons.
- CSV export.
- Graph and report downloads.

For large experiments, the dashboard should display aggregated results and sampled events. Recording every event for visualization would introduce substantial storage and processing overhead.

---

# 11. Phase 9 — Experimental evaluation

**Estimated duration — Week 7–8**

We need to experimentally demonstrate which enhancements are useful and under what conditions.

## 11.1 Algorithms and variants

We should evaluate the following ten policy configurations.

| ID | Algorithm | Purpose |
|---|---|---|
| A1 | FIFO | Basic comparison |
| A2 | LRU | Recency comparison |
| A3 | LFU | Frequency comparison |
| A4 | GDSF | Cost and size comparison |
| A5 | Original LARC | Base paper validation |
| A6 | LARC byte-budget adaptation | Fair mixed-size comparison |
| A7 | E-LARC with fixed weights, no cooperation | Size-aware scoring evaluation |
| A8 | E-LARC with adaptive weights, no cooperation | Adaptation evaluation |
| A9 | E-LARC with fixed weights and cooperation | Cooperation evaluation |
| A10 | Full E-LARC | Complete proposed algorithm |

This approach is known as an **ablation study**. It allows us to identify the contribution of individual enhancements.

## 11.2 Network topologies

| Topology | Purpose |
|---|---|
| Custom six-router network | Development and live demonstration |
| GARR | Base-paper-aligned evaluation |
| GEANT | Base-paper-aligned evaluation |
| Rocketfuel | Larger network evaluation |

The exact topology datasets, versions and router placements must be verified during setup.

## 11.3 Experimental scenarios

| Experiment | Variable changed | What we investigate |
|---|---|---|
| E1 | Cache capacity | Performance under limited storage |
| E2 | Zipf popularity | Impact of demand concentration |
| E3 | Object sizes | Storage efficiency |
| E4 | Request arrival rate | Performance under heavy demand |
| E5 | Link bandwidth | Congestion awareness |
| E6 | Popular content set | Adaptation speed |
| E7 | Regional demand overlap | Benefits of cooperation |
| E8 | Summary exchange interval | Coordination cost |
| E9 | Network topology | Scalability and generalization |
| E10 | Multiple changing conditions | Overall robustness |

## 11.4 Performance metrics

### Cache hit ratio

\[
CHR=\frac{Cache\ Hits}{Total\ Requests}\times100
\]

### Byte hit ratio

\[
BHR=\frac{Bytes\ Served\ From\ Caches}{Total\ Requested\ Bytes}
\times100
\]

### Average retrieval latency

\[
L_{avg}=\frac{\sum_{i=1}^{N}RetrievalTime_i}{N}
\]

### Path stretch

\[
PS=\frac{Actual\ Request\ Hops}
{Shortest\ Path\ Hops\ To\ Origin}
\]

### Additional measurements

- Origin traffic.
- Total network traffic.
- Per-link utilization.
- Cache occupancy.
- Content diversity.
- Replication count.
- Peer hit ratio.
- Popularity-shift recovery time.
- Control-message overhead.
- Simulation execution time.
- Peak memory consumption.

## 11.5 Fair comparison methodology

Every algorithm must receive the same

- Network topology.
- Content catalogue.
- Request sequence.
- Request timestamps.
- Client locations.
- Cache budgets.
- Bandwidth changes.
- Warm-up conditions.
- Random seed.

I recommend starting with five independent seeds during pilot testing and targeting at least ten for the principal final comparisons, subject to measured runtime and statistical variability.

Report paired performance differences and 95% confidence intervals.

The aim is to establish whether E-LARC improves performance. We should report negative results and trade-offs as well.

---

# 12. Testing strategy

| Test case | Expected result |
|---|---|
| Request previously cached content | Local cache hit |
| Request uncached content | Upstream retrieval |
| Request oversized content | Delivered without storage |
| Cache becomes full | Appropriate replacement |
| Multiple evictions required | Sufficient space released |
| Admission rejected | Existing cache remains unchanged |
| Repeated LARC cache hits | CAS reinforcement |
| Inactive cached content | Score decreases |
| Sudden popularity shift | Demand trend changes |
| Link becomes congested | Retrieval-delay importance increases |
| Neighbor contains content | Beneficial peer retrieval |
| Neighbor advertisement expires | Entry ignored |
| Neighbor advertisement is stale | Upstream fallback |
| Duplicate simultaneous requests | Shared pending retrieval |
| Same simulation seed | Reproducible workload |
| Cooperation enabled | Control traffic included in results |

---

# 13. Implementation timeline

I recommend the following eight-week schedule, assuming the simulator integration is feasible within the first week.

| Week | Activities | Expected deliverable |
|---|---|---|
| 1 | Literature review, Icarus setup, network topology | Working network simulation |
| 2 | Workload generation and original LARC | Validated base algorithm |
| 3 | FIFO, LRU, LFU, GDSF and byte-based storage | Baseline comparison system |
| 4 | Link capacity, congestion and dynamic demand | Network-aware simulation |
| 5 | Six-factor scoring and adaptive weights | Enhanced caching algorithm |
| 6 | Neighbor coordination and event collection | Complete E-LARC implementation |
| 7 | Comparative experiments and dashboard | Experimental results |
| 8 | Statistical analysis, dashboard completion, documentation | Final project and demonstration |

### Suggested academic review milestones

| Review | Demonstration |
|---|---|
| Zeroth review | Problem statement, research gap, proposed architecture |
| First review | Network simulation, original LARC and baseline algorithms |
| Second review | Adaptive scoring, variable-size caching and cooperation |
| Final review | Complete dashboard, comparative experiments and results |

---

# 14. How we will demonstrate the project to the panel

## Demonstration 1 — Original LARC

Run a simulation showing how requests travel through routers, how CAS is calculated and how content is cached or replaced.

## Demonstration 2 — Variable-sized content

Introduce large and small objects. Show how E-LARC evaluates multiple possible evictions before storing a large object.

## Demonstration 3 — Network congestion

Reduce upstream bandwidth during a simulation.

Show how retrieval latency changes and how E-LARC adjusts its scoring weights.

## Demonstration 4 — Cooperative caching

Request content available at a neighboring router.

Show the peer retrieval, avoided origin request and associated coordination cost.

## Demonstration 5 — Changing popularity

Change the popular content set during a simulation.

Compare how quickly LARC and E-LARC recover.

## Demonstration 6 — Final comparison

Replay identical workloads across all algorithms and display their results in the dashboard.

This gives the panel a visible demonstration of both the implementation and the research contribution.

---

# 15. What we should avoid adding initially

Based on our earlier discussions, I would keep the following outside the core implementation.

| Feature | Reason |
|---|---|
| Machine learning | Introduces an additional prediction and training problem |
| Real HTTP proxy server | Separate implementation environment from the primary simulation |
| Physical routers | Unnecessary for simulation-based evaluation |
| Cloud deployment | No dependency for completing the research |
| Blockchain | Unrelated to the research question |
| Multi-hop cooperative discovery | Adds routing complexity and loop prevention requirements |
| Full video streaming platform | Unnecessary when object-level simulation can measure transfer costs |

A separate HTTP demonstration can remain an optional extension if time permits.

---

# 16. Final recommendation

I would divide the entire project into three major implementation milestones.

### Milestone 1 — Reproduce the base algorithm

- Distributed simulation.
- Network topology.
- Workload generation.
- Original LARC.
- Comparison algorithms.

### Milestone 2 — Implement our research contribution

- Variable-sized caching.
- Multi-object eviction.
- Dynamic priority scoring.
- Popularity trend detection.
- Congestion monitoring.
- Cooperative caching.

### Milestone 3 — Prove and demonstrate the contribution

- Automated comparative experiments.
- Ablation studies.
- Statistical analysis.
- Interactive dashboard.
- Final report and presentation.

**We should start with the simulation engine and original LARC implementation.** The dashboard should follow once we have verified simulation data to display.

This plan addresses the panel's concern by preserving the distributed caching architecture of the IEEE paper and extending its storage, scoring, retrieval and evaluation mechanisms.

The eight-week estimate, adaptive thresholds, benefit formula and dashboard stack are my proposed implementation decisions. They remain subject to feasibility testing.
