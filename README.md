<img src="assets/nightshift/skyline.svg" width="100%" alt="Dhyanesh S — Full-stack developer in Vellore, India. Backend systems and developer tools.">

<p align="center">
<a href="https://www.linkedin.com/in/dhyanesh-s-6a42b3411/"><img src="assets/nightshift/linkedin.svg" width="32%" alt="LinkedIn"></a>
<a href="mailto:dhyanesh263@gmail.com"><img src="assets/nightshift/email.svg" width="32%" alt="Email"></a>
<a href="https://github.com/Dhyanesh2603?tab=repositories"><img src="assets/nightshift/repos.svg" width="32%" alt="Repositories"></a>
</p>

I’m **Dhyanesh**, a Computer Science undergraduate at **VIT Vellore**. I build full-stack apps and developer tools. My favorite problems start with a simple action like clicking **Delete** and end up deep in the database.

## Project directory

<p align="center">
<a href="https://github.com/Dhyanesh2603/axiom"><img src="assets/nightshift/axiom.svg" width="49%" alt="axiom · Rust storage engine"></a>
<a href="https://github.com/Dhyanesh2603/Nous"><img src="assets/nightshift/nous.svg" width="49%" alt="Nous · Code intelligence"></a><br>
<a href="https://github.com/Dhyanesh2603/Vaultix"><img src="assets/nightshift/vaultix.svg" width="49%" alt="Vaultix · File storage"></a>
<a href="https://github.com/Dhyanesh2603/MockForge"><img src="assets/nightshift/mockforge.svg" width="49%" alt="MockForge · Real-time coding"></a>
</p>

**Try it in your browser** &nbsp; / &nbsp; [Open the Onyx desktop ↗](https://os-onyx.vercel.app) &nbsp; · &nbsp; [Step through an algorithm in Algora ↗](https://algora-engine.vercel.app)

## Under the hood

<details>
<summary><strong>00 &nbsp; Vaultix</strong> &nbsp; / &nbsp; What survives a delete?</summary>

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

</details>

<details>
<summary><strong>01 &nbsp; Axiom</strong> &nbsp; / &nbsp; Why does an update need two histories?</summary>

Suppose a payment changes an invoice from pending to paid. The new status **replaces** the pending status. The payment **caused** the change. Those links point to different facts.

In my Rust storage engine, each immutable assertion carries both sets of links.

```rust
pub supersedes: BTreeSet<AssertionId>,
pub causes: BTreeSet<AssertionId>,
```

[Explore Axiom](https://github.com/Dhyanesh2603/axiom) &nbsp; · &nbsp; [Read the assertion type ↗](https://github.com/Dhyanesh2603/axiom/blob/9e203c48382a5d1ab7cbbe255e262a9837edd624/crates/axiom-core/src/assertion.rs#L15-L30)

</details>

<details>
<summary><strong>02 &nbsp; Nous</strong> &nbsp; / &nbsp; Which files could break after a one-line edit?</summary>

```text
checkout.ts ─┐
             ├── cart.ts ── money.ts
receipt.ts ──┘
```

If I change `money.ts`, I want to follow imports backwards. In this example, that takes me to `cart.ts`, then to both screens that use it.

I built Nous with Tree-sitter, NetworkX and React. The graph gives reviewers a shortlist of files to inspect. Runtime behavior can still hide dependencies.

[Explore Nous](https://github.com/Dhyanesh2603/Nous) &nbsp; · &nbsp; [Follow an import into the graph ↗](https://github.com/Dhyanesh2603/Nous/blob/d0dd117c4931f32f80cc8664a37fd62ff473a8bb/backend/app/graph/dependency_graph.py#L41-L81)

</details>

<details>
<summary><strong>03 &nbsp; TheLastSeat</strong> &nbsp; / &nbsp; What if a worker outlives its Redis lock?</summary>

A worker can pause long enough for another request to acquire the same lease. The first worker may resume with an outdated view of the seat.

My reservation service uses Redis to limit contention. It then locks the PostgreSQL row and checks the seat’s current state before creating a hold.

[Explore Praxis](https://github.com/Dhyanesh2603/Praxis) &nbsp; · &nbsp; [Inspect the reservation checks ↗](https://github.com/Dhyanesh2603/Praxis/blob/5d0c1ff7761f70d8c8be9a6d8db68f2606d73bfa/the-last-seat/backend/app/services/seat_service.py#L65-L125)

</details>

<details>
<summary><strong>04 &nbsp; MockForge</strong> &nbsp; / &nbsp; What happens when a candidate reconnects?</summary>

The socket is temporary. The candidate’s place in a coding match needs to last longer.

I built a React coding arena with Socket.IO rooms. The join handler associates the connection with a room and user, updates the participant record, then loads the match state.

[Explore MockForge](https://github.com/Dhyanesh2603/MockForge) &nbsp; · &nbsp; [Read the join handler ↗](https://github.com/Dhyanesh2603/MockForge/blob/36f42342f95f116f9e29d4d595767fd4356b1fcc/server/src/services/clashSocketService.js#L23-L42)

</details>

<details>
<summary><strong>Browse the rest of my work</strong></summary>

- [Onyx Kernel](https://github.com/Dhyanesh2603/MyOs/tree/main/onyx-kernel) — A bare-metal x86-64 kernel in Rust, alongside the browser desktop.
- [FestPass](https://github.com/Dhyanesh2603/festpass-ticketing) — Seat holds, payments and QR check-in.
- [UniEmu](https://github.com/Dhyanesh2603/uniemu) — Binary inspection and emulation.
- [Praxis](https://github.com/Dhyanesh2603/Praxis) — Backend services for reservations, telemetry, change detection and incident attribution.
- [Flutter apps](https://github.com/Dhyanesh2603/flutter-apps) — Offline productivity, campus lost and found, and study tools.
- [Web and blogs](https://github.com/Dhyanesh2603/web-and-blogs) — Editorial sites and frontend projects.

</details>

<img src="assets/nightshift/stack.svg" width="100%" alt="Systems: Rust, C++, Linux, Docker. Services: Python, FastAPI, Node.js, Express, Socket.IO. Data: PostgreSQL, SQLite, Redis, SQLAlchemy. UI: TypeScript, React, Three.js, Dart, Flutter. Analysis: Tree-sitter, NetworkX, Graph-RAG.">

### Let’s build something together

I’m looking for **software engineering internships** in backend infrastructure, developer tools and full-stack development. [dhyanesh263@gmail.com](mailto:dhyanesh263@gmail.com) &nbsp; · &nbsp; [LinkedIn](https://www.linkedin.com/in/dhyanesh-s-6a42b3411/)
