# Dhyanesh S

**Full-stack developer**  
Backend systems · Developer tools · Applied AI

Computer Science student at VIT Vellore. I build software across the stack, with a focus on backend services, storage, and tools that make complex systems easier to understand.

[Portfolio](https://github.com/Dhyanesh2603/portfolio) · [LinkedIn](https://www.linkedin.com/in/dhyanesh-s-6a42b3411/) · [Email](mailto:dhyanesh263@gmail.com)

---

## About me

I’m interested in how software behaves after the happy path. A request might arrive twice, a worker might restart, or a user might need an older version of a file. I like designing the API, persistence layer and interface together so those cases have a clear outcome.

I work with MAA Business Solutions on internal data-processing pipelines and workflow automation. I’m interested in making recurring processes easier to run, inspect and maintain.

My personal work includes a Rust storage engine, a local-first code analysis platform, a file storage service and real-time coding tools. I also build interfaces that expose the state of these systems, from graph exploration to browser-based editors.

## Technical skills

| Area | Technologies |
| --- | --- |
| Programming languages | Python · TypeScript · JavaScript · Rust · SQL |
| Frontend | React · Next.js · Tailwind CSS · Flutter |
| Backend | FastAPI · Node.js · Express · Socket.IO |
| Databases | PostgreSQL · SQLite · Redis |
| Data access | SQLAlchemy |
| Analysis tools | Tree-sitter · NetworkX |
| Development | Git · Docker · Docker Compose · Linux |
| Deployment | Vercel |

## Backend & systems

### Storage and persistence

I’m working with immutable records, content-addressed storage and version history. I pay attention to the difference between a write being accepted and the data being recoverable after a restart. I also consider when stored content can safely be removed and how a reader can access an earlier version.

### APIs and real-time services

I build HTTP APIs with explicit request and response contracts. For interactive applications, I use socket connections to exchange updates while keeping durable application state separate from the connection itself. Reconnects, duplicate requests and concurrent updates are cases I want to make observable and testable.

### Source analysis

I use syntax trees and dependency graphs to explore relationships across a codebase. These models can help identify the files affected by a change. I’m also interested in where static analysis loses information, particularly around dynamic behavior.

## Selected repositories

| Repository | What you’ll find |
| --- | --- |
| [Axiom](https://github.com/Dhyanesh2603/axiom) | Rust storage engine with immutable assertions, causal links and composable views. |
| [Nous](https://github.com/Dhyanesh2603/Nous) | Local-first source analysis with parsing, dependency graphs and an interactive interface. |
| [Vaultix](https://github.com/Dhyanesh2603/Vaultix) | FastAPI file storage with SHA-256 deduplication, version history and sharing. |
| [MockForge](https://github.com/Dhyanesh2603/MockForge) | Technical interview and coding platform with a real-time multiplayer arena. |
| [MyOs](https://github.com/Dhyanesh2603/MyOs) | Operating-system experiments and a browser desktop environment. |
| [Algora](https://github.com/Dhyanesh2603/algora) | Algorithm visualization with deterministic execution traces and interactive rendering. |
| [WorkLogix](https://github.com/Dhyanesh2603/worklogix) | Desktop activity tracking and a web portal for timesheet management. |

## Frontend development

I use React and TypeScript to build interfaces around APIs and live state. I care about loading, empty and error states, keyboard access, and keeping the data model understandable as a view grows.

For visualization-heavy work, I separate the data or execution trace from its rendering. That lets a graph, editor or playback control reuse the same underlying state and makes it easier to inspect unexpected behavior.

## Tools I use

| Task | Tools |
| --- | --- |
| Build and inspect APIs | FastAPI · Node.js · HTTP clients |
| Model and query data | PostgreSQL · SQLite · SQLAlchemy |
| Run local services | Docker Compose |
| Explore source structure | Tree-sitter · NetworkX |
| Build interfaces | React · TypeScript · Tailwind CSS |
| Review changes | Git · GitHub |

## GitHub activity

<img width="100%" src="assets/orbit/activity.svg" alt="Public GitHub activity over 26 weeks">

<img width="100%" src="assets/orbit/languages.svg" alt="Language distribution across public repositories">

<sub>Snapshot from 30 December 2026. Language share is based on bytes in public, non-fork repositories. [Chart script](scripts/dashboard.py)</sub>

---

## Connect

I’m interested in software engineering internships and collaborations involving backend systems, developer tools and full-stack applications.

[Email](mailto:dhyanesh263@gmail.com) · [LinkedIn](https://www.linkedin.com/in/dhyanesh-s-6a42b3411/) · [All repositories](https://github.com/Dhyanesh2603?tab=repositories)
