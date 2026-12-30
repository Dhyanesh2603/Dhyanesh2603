[← Back to profile](https://github.com/Dhyanesh2603)

# Source guide

Five questions from my projects. Each example links to a specific revision so the relevant lines stay in view.

## Vaultix

**What survives a delete?**

Two people upload the same PDF to [Vaultix](https://github.com/Dhyanesh2603/Vaultix). One replaces it with a newer draft. The other permanently deletes their copy. Can the server reclaim the original bytes?

```diff
- Sam    / report.pdf     → original
+ Sam    / report.pdf     → revised
- Alex   / copy.pdf       → original
```

**Keep the original.** Sam can still roll back to it.

```text
Sam
 ├─ current version ──── revised
 └─ previous version ─── original
                           ↑
                  still referenced
```

I use one SHA-256 digest per file. Before removing the bytes, the cleanup function checks both user files and historical versions. That second check is what keeps rollback working.

[Read the cleanup function ↗](https://github.com/Dhyanesh2603/Vaultix/blob/076b36883cb4b56c77f5aee83012ff7eaa2dd0ff/main.py#L258-L268) &nbsp; · &nbsp; [See how uploads share storage ↗](https://github.com/Dhyanesh2603/Vaultix/blob/076b36883cb4b56c77f5aee83012ff7eaa2dd0ff/main.py#L744-L776)

## Axiom

**Why does an update need two histories?**

Suppose a payment changes an invoice from pending to paid. The new status **replaces** the pending status. The payment **caused** the change. Those links point to different facts.

In my Rust storage engine, each immutable assertion carries both sets of links.

```rust
pub supersedes: BTreeSet<AssertionId>,
pub causes: BTreeSet<AssertionId>,
```

[Explore Axiom](https://github.com/Dhyanesh2603/axiom) &nbsp; · &nbsp; [Read the assertion type ↗](https://github.com/Dhyanesh2603/axiom/blob/9e203c48382a5d1ab7cbbe255e262a9837edd624/crates/axiom-core/src/assertion.rs#L15-L30)

## Nous

**Which files could break after a one-line edit?**

```text
checkout.ts ─┐
             ├── cart.ts ── money.ts
receipt.ts ──┘
```

If I change `money.ts`, I want to follow imports backwards. In this example, that takes me to `cart.ts`, then to both screens that use it.

I built Nous with Tree-sitter, NetworkX and React. The graph gives reviewers a shortlist of files to inspect. Runtime behavior can still hide dependencies.

[Explore Nous](https://github.com/Dhyanesh2603/Nous) &nbsp; · &nbsp; [Follow an import into the graph ↗](https://github.com/Dhyanesh2603/Nous/blob/d0dd117c4931f32f80cc8664a37fd62ff473a8bb/backend/app/graph/dependency_graph.py#L41-L81)

## TheLastSeat

**What if a worker outlives its Redis lock?**

A worker can pause long enough for another request to acquire the same lease. The first worker may resume with an outdated view of the seat.

My reservation service uses Redis to limit contention. It then locks the PostgreSQL row and checks the seat’s current state before creating a hold.

[Explore Praxis](https://github.com/Dhyanesh2603/Praxis) &nbsp; · &nbsp; [Inspect the reservation checks ↗](https://github.com/Dhyanesh2603/Praxis/blob/5d0c1ff7761f70d8c8be9a6d8db68f2606d73bfa/the-last-seat/backend/app/services/seat_service.py#L65-L125)

## MockForge

**What happens when a candidate reconnects?**

The socket is temporary. The candidate’s place in a coding match needs to last longer.

I built a React coding arena with Socket.IO rooms. The join handler associates the connection with a room and user, updates the participant record, then loads the match state.

[Explore MockForge](https://github.com/Dhyanesh2603/MockForge) &nbsp; · &nbsp; [Read the join handler ↗](https://github.com/Dhyanesh2603/MockForge/blob/36f42342f95f116f9e29d4d595767fd4356b1fcc/server/src/services/clashSocketService.js#L23-L42)
