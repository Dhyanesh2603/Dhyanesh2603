<img width="100%" src="assets/orbit/orbit.svg" alt="Dhyanesh S — Full-stack developer focused on backend systems and developer tools. Computer Science at VIT Vellore.">

<p align="center">
<a href="SOURCE.md"><img width="24%" src="assets/orbit/nav-guide.svg" alt="Source guide"></a><a href="https://github.com/Dhyanesh2603?tab=repositories"><img width="24%" src="assets/orbit/nav-repos.svg" alt="Repositories"></a><a href="https://www.linkedin.com/in/dhyanesh-s-6a42b3411/"><img width="24%" src="assets/orbit/nav-linkedin.svg" alt="LinkedIn"></a><a href="mailto:dhyanesh263@gmail.com"><img width="24%" src="assets/orbit/nav-email.svg" alt="Email"></a>
</p>

I’m **Dhyanesh**, a Computer Science student at VIT Vellore. I like taking a system apart until I can explain the one line that keeps it from losing data.

One example is [this cleanup check in Vaultix](https://github.com/Dhyanesh2603/Vaultix/blob/076b36883cb4b56c77f5aee83012ff7eaa2dd0ff/main.py#L258-L268). A file can disappear from every user’s current folder and still be the only copy of an older version. That’s why I check two tables before deleting the bytes.

## On my workbench

- **Crash recovery.** If a write stops halfway through, which facts should survive a restart? I’m exploring that question with [Axiom’s deterministic simulator](https://github.com/Dhyanesh2603/axiom/tree/main/crates/axiom-sim).
- **Code navigation.** If I rename an export, which callers will a static analyzer miss? I’m interested in the gap between [the import graph](https://github.com/Dhyanesh2603/Nous/blob/d0dd117c4931f32f80cc8664a37fd62ff473a8bb/backend/app/graph/dependency_graph.py#L41-L81) and what actually runs.
- **Code review.** My rule is simple. If I can’t explain the failure case, I’m not ready to merge.

## GitHub activity

<img width="100%" src="assets/orbit/activity.svg" alt="GitHub contributions across 26 weeks, with active days, longest streak, weekly totals and weekday distribution.">

<img width="100%" src="assets/orbit/languages.svg" alt="Language share by bytes across my public, non-fork repositories, excluding this profile.">

<sub>Snapshot from 30 December 2026. The language chart measures code size. [How I generated these charts](scripts/dashboard.py)</sub>

## Build with me

**Got an import that fools a dependency graph?** [Send a small example to Nous](https://github.com/Dhyanesh2603/Nous/issues). Two or three files, the edge you expected, and the edge you got are enough to start a conversation.

**Interested in storage engines?** Try the same sequence of writes twice, interrupt one run, then compare the committed state after recovery. If you find a mismatch, [share the seed and steps in Axiom](https://github.com/Dhyanesh2603/axiom/issues).

<details>
<summary><strong>How I like to work on a bug</strong></summary>

1. Reduce it to the smallest input that still fails.
2. Write down what must remain true after the operation.
3. Turn that expectation into a test and watch it fail.
4. Make the change, then rerun the original case and the test.

[Read five decisions in the actual code](SOURCE.md)

</details>

<details>
<summary><strong>My everyday tools</strong></summary>

| What I’m doing | What I reach for |
| --- | --- |
| Building APIs | Python, FastAPI, Node.js, Express |
| Modeling state | Rust, PostgreSQL, SQLite, Redis |
| Making tools visual | TypeScript, React, Three.js, Flutter |
| Inspecting source | Tree-sitter, NetworkX |
| Reproducing a backend issue | Docker Compose, Git, Linux |

</details>

---

I’m open to **software engineering internships** and collaborations on developer tools and backend infrastructure. [Email me](mailto:dhyanesh263@gmail.com) or [find me on LinkedIn](https://www.linkedin.com/in/dhyanesh-s-6a42b3411/).
