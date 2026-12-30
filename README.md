<img width="100%" src="assets/console/masthead.svg" alt="Dhyanesh S — Full-stack developer focused on backend systems and developer tools">

<p align="center">
<a href="SOURCE.md">Source guide</a> · <a href="https://github.com/Dhyanesh2603?tab=repositories">Repositories</a> · <a href="https://www.linkedin.com/in/dhyanesh-s-6a42b3411/">LinkedIn</a> · <a href="mailto:dhyanesh263@gmail.com">Email</a>
</p>

## About me

I’m Dhyanesh, a Computer Science student at VIT Vellore and a full-stack developer with a particular interest in the systems behind the interface. I build APIs, model persistent state, and make tools that help me understand code and infrastructure.

I enjoy the point where an application stops being a collection of screens and becomes a set of contracts. What happens if a request is retried? Which version should a reader see? Can someone reproduce a bug from the evidence we left behind? Those questions shape how I approach a build.

This profile is my working notebook. For the larger project stories and visual case studies, visit [my portfolio](https://github.com/Dhyanesh2603/portfolio). For a closer look at individual decisions, open the [source guide](SOURCE.md).

## My engineering workbench

<img width="100%" src="assets/console/workbench.svg" alt="Engineering workflow: model state, break the system, verify invariants, explain trade-offs">

### From a bug report to a useful test

1. **Model the state.** Write down the records involved, who can change them, and which changes must happen together.
2. **Break the sequence.** Try a retry, a stale read, a process restart, or two requests arriving together.
3. **Verify the invariant.** Make the smallest reproducible case into a test. Check the persisted result as well as the response.
4. **Explain the decision.** Leave a short note about the trade-off and the failure mode the change addresses.

For example, deleting a file in Vaultix should not erase bytes that an older version still references. The [cleanup function](https://github.com/Dhyanesh2603/Vaultix/blob/076b36883cb4b56c77f5aee83012ff7eaa2dd0ff4/main.py#L258-L268) checks both current files and version history before removing stored content.

## Questions I’m exploring

<details>
<summary><strong>Storage and recovery</strong></summary>

A write-ahead log makes the order of operations visible. The interesting questions start at the boundary between an accepted write and a recoverable one. In [Axiom](https://github.com/Dhyanesh2603/axiom), I’m exploring immutable assertions, causal links and deterministic simulation. I want a failing sequence to be easy to replay.

[Read the assertion model](https://github.com/Dhyanesh2603/axiom/blob/9e203c48382a5d1ab7cbbe255e262a9837edd624/crates/axiom-core/src/assertion.rs#L15-L30).

</details>

<details>
<summary><strong>Dependency analysis</strong></summary>

A dependency graph can help narrow a code review after an export changes. Static imports give us useful edges, while dynamic loading and runtime behavior can escape that model. In [Nous](https://github.com/Dhyanesh2603/Nous), I use parsing and graph traversal to make those edges inspectable.

[Follow the graph builder](https://github.com/Dhyanesh2603/Nous/blob/d0dd117c4931f32f80cc8664a37fd62ff473a8bb/backend/app/graph/dependency_graph.py#L41-L81).

</details>

<details>
<summary><strong>Concurrency and real-time state</strong></summary>

A lock can expire while its owner is still working. A reservation service needs to check the authoritative state before committing a hold. A real-time coding match has a related problem when a socket disconnects and reconnects.

The reservation checks live in [Praxis](https://github.com/Dhyanesh2603/Praxis/blob/5d0c1ff7761f70d8db68f2606d73bfa3108356b1/the-last-seat/backend/app/services/seat_service.py#L65-L125). The room join path in [MockForge](https://github.com/Dhyanesh2603/MockForge/blob/36f42342f95f116f9e29d4d595767fd4356b1fcc/server/src/services/clashSocketService.js#L23-L42) connects a temporary socket to a participant and loads match state.

</details>

## Tools I work with

<img width="100%" src="assets/console/toolchain.svg" alt="Toolchain organized into interface, services, state, and systems tooling">

I choose tools around the problem. A typed interface helps keep UI and API contracts visible. A relational database gives me a place to enforce constraints. For source analysis, syntax trees and graphs make the intermediate results easier to inspect.

## GitHub activity

<img width="100%" src="assets/orbit/activity.svg" alt="GitHub contribution activity over 26 weeks">

<img width="100%" src="assets/orbit/languages.svg" alt="Language distribution by bytes in public repositories">

<sub>Snapshot from 30 December 2026. Language share is based on public, non-fork repositories, excluding this profile. [Chart generation script](scripts/dashboard.py).</sub>

## Work with me

I’m interested in software engineering internships and collaborations on backend infrastructure, developer tools and full-stack applications.

- **Have a tricky dependency example?** [Open an issue in Nous](https://github.com/Dhyanesh2603/Nous/issues) with the smallest files that reproduce it.
- **Working on storage recovery?** [Share a sequence in Axiom](https://github.com/Dhyanesh2603/axiom/issues) with the expected state and any replay seed.
- **Want to discuss a role or a build?** [Email me](mailto:dhyanesh263@gmail.com) or [connect on LinkedIn](https://www.linkedin.com/in/dhyanesh-s-6a42b3411/).

---

[Explore the source guide](SOURCE.md) · [Browse all repositories](https://github.com/Dhyanesh2603?tab=repositories)
