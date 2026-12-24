# Roadmap

This roadmap tracks where `spec-driven-dev` is headed next. Priorities shift based on real-world usage, host compatibility feedback, and contributions from the community.

> **Forked the repo? Share what you built!**
> If you modified a skill, adapted a template, added a validator check, or tested a new AI coding host in your fork, we'd love to hear about it! Share your changes or feature requests in [GitHub Discussions](https://github.com/sasi86/spec-driven-dev/discussions) (or open a [Feature Request](https://github.com/sasi86/spec-driven-dev/issues/new?template=feature_request.yml)).

## Current Focus (`v2.x` Quality & Ecosystem)

- **Host compatibility & setup guides** — Verify and document installation, Python validator execution, and sequential review fallbacks across **Codex**, **Windsurf**, **Cline**, and other Agent Skills hosts in [`docs/harnesses.md`](docs/harnesses.md).
- **Multi-stack `examples/` walkthroughs** — Add complete, validator-passing sample projects in **Python/FastAPI**, **Node.js/TypeScript**, and **Go** so newcomers can see a realistic thin vertical slice end-to-end.
- **Deterministic validator test suites** — Add dependency-free `unittest` suites covering valid, invalid, and edge-case artifacts for `validate_prd.py`, `validate_milestone.py`, and other gate scripts.
- **Validator strictness & ergonomics** — Add optional `--require-ready` / `--strict` flags, handle edge cases in ID ordering and placeholder detection, and align Open Questions and `gate_status` documentation across skills.

## Planned New Skill

### `/sdd-research` *(Optional stage between `/sdd-discover` and `/sdd-prd`)*

An evidence-backed landscape, competitor friction, adjacent-domain, and early feasibility research skill designed to ground PRDs without breaking `/sdd-prd`'s strict sourcing contract:

- **Artifact & versioning:** Generates `docs/research.md` (with `docs/research-vN.md` version support) backed by a dedicated zero-dependency `validate_research.py` gate (`READY_FOR_PRD` vs. `BLOCKED_BY_OPEN_DECISIONS`).
- **Evidence-driven workflow:** Covers abstracted-primitive framing, a competitor & prior-art matrix (SaaS / OSS / DIY), mined user friction across 5 buckets (*Complexity / UX bloat*, *Pricing / packaging*, *Trust / privacy / lock-in*, *Missing workflows / integrations*, *Reliability / performance*), adjacent-domain inspiration, early feasibility & build-vs-leverage signals, and `docs/project-idea.md` reconciliation.
- **Zero-impact optionality:** When `docs/research.md` is absent, `/sdd-prd` and `/sdd-status` behave identically to today. When present, `/sdd-prd` imports only its user-approved feed-forward decisions alongside `docs/project-idea.md`, flagging any conflict in `12. Gaps`.

## Exploring / Next Up

- **Cross-reference integrity checks in `validate_prd.py`** — Verify that `AC-X.Y (FR-#)`, `[US-#]`, `[M#]`, and §11 `Covers:` references all resolve to real IDs.
- **Delta `prd-v2.md` tooling** — Better support for evolving requirements across versioned PRDs without renumbering existing `FR-#` / `NFR-#` IDs.
- **Community-requested workflows** — Driven by feedback from fork owners and [GitHub Discussions](https://github.com/sasi86/spec-driven-dev/discussions).

## How to Contribute

- **First-time contributor?** Browse [`good first issue`](https://github.com/sasi86/spec-driven-dev/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) tickets for scoped, self-contained starting points.
- **Testing a new host?** Submit a [Host Compatibility Report](https://github.com/sasi86/spec-driven-dev/issues/new?template=host_compatibility.yml).
- **Ready to submit code or docs?** Read [`CONTRIBUTING.md`](CONTRIBUTING.md) for repo layout, local checks, and PR guidelines.
