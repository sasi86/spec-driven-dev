# /sdd-prd

Turn a validated `docs/project-idea.md` into a rigorous, strictly sourced, traceable Product Requirements Document (`docs/prd.md`).

## What it does

`sdd-prd` treats `docs/project-idea.md` (or a user-specified idea file) as the **sole** source of requirements so unconfirmed notes or assumptions never leak into the spec:

1. **Enforces the Stage 1 Gate:** Inspects `## 11. Open questions` in the idea file. If unresolved items remain, it stops, lists them, and refuses to write the PRD.
2. **Stays at behavioral altitude (anti-weeds):** Specifies *what* the system must do and *why*—never prescribing database schemas, frameworks, or internal routes unless explicitly mandated in `docs/project-idea.md`.
3. **Never invents details:** Anything missing from the idea file is logged under `## 12. Gaps` instead of guessed.
4. **Builds end-to-end traceability:**
   - **Key User Journeys (§5):** Opens §5 with a Mermaid or numbered user journey linking `US-#` stories for multi-step/multi-role products.
   - **User Stories & Acceptance Criteria (`US-#` / `AC-X.Y`):** Uses `Given / When / Then` criteria citing the `FR-#` each verifies.
   - **Functional Requirements (`FR-#`):** Numbered sequentially and tagged `[Must|Should|Could] [M#] [US-#]`.
   - **Non-Functional Requirements (`NFR-#`):** Categorized and objectively measurable.
   - **Non-Happy-Path Checklist:** Checks core flows against *Empty, Error, Offline/Degraded, Unauthorized, and Boundary* states.
   - **Thin-Vertical-Slice Milestones (`M1..Mn`):** Each milestone delivers end-to-end user value (never horizontal layers).
5. **Pre-Write Source Reconciliation Gate:** Presents a reconciliation summary across all 11 sections of `docs/project-idea.md` and waits for your approval before writing `docs/prd.md`.
6. **Preserves `v2+` IDs:** When evolving an existing PRD (`docs/prd-v2.md` or `Version: v2`), never reuses or renumbers shipped `FR-#`/`NFR-#` IDs—retired IDs are marked `[Deprecated]` or `[Superseded by FR-X]` and new requirements append sequentially.

## When to use it

- Immediately after `/sdd-discover` reports `READY_FOR_PRD`.
- When evolving product requirements to `v2+` after milestone validation.

## What you get

A 12-section `docs/prd.md` using the [PRD template](../../skills/sdd-prd/assets/prd-template.md), validated by:

```bash
python <plugin-dir>/skills/sdd-prd/scripts/validate_prd.py docs/prd.md
```

The validator reports one of these six `gate_status` values (independently of the overall `PASS`/`FAIL` result):

- **`READY_FOR_ARCHITECTURE`:** `## 12. Gaps` contains only `None` (an optional trailing period and any letter case are accepted). When the rest of the document is valid, it is ready for [`/sdd-architecture`](sdd-architecture.md).
- **`HAS_OPEN_GAPS`:** The Gaps section contains unresolved content.
- **`MISSING_FILE`:** The requested PRD file does not exist.
- **`EMPTY_FILE`:** The requested PRD file exists but is empty.
- **`INVALID_GAPS`:** The Gaps section exists but has no content; write `None` or list unresolved gaps.
- **`UNKNOWN`:** The validator could not find `## 12. Gaps` (and reports the missing required section as a validation error).

Non-fatal quality findings are printed on indented lines prefixed with `WARN:`. A passing validation with warnings remains a `PASS` and includes the warning count in its first line; a failing validation prints any warnings after its `ERROR:` lines. Warnings cover missing metadata, missing Key User Journeys guidance for multiple stories, missing or incomplete `FR-#` traceability tags, and missing `FR-#` or `NFR-#` definitions.

Optionally, on hosts supporting isolated subagents, you can request a **Goldfish Comprehension Review**—a zero-context subagent reads *only* `docs/prd.md` to catch ambiguities, untestable phrasing, or broken traceability references.

## Examples

```text
/sdd-prd
```

```text
/sdd-prd Use docs/project-idea-v2.md to produce docs/prd-v2.md without renumbering shipped v1 FR IDs.
```

## Full instructions

Read the [`sdd-prd` skill instructions](../../skills/sdd-prd/SKILL.md), [PRD Authoring Guide](../../skills/sdd-prd/references/prd-guide.md), and [`validate_prd.py`](../../skills/sdd-prd/scripts/validate_prd.py) in the repository.
