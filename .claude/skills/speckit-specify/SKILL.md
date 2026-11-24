---
name: speckit-specify
description: Turn a natural-language feature description into a business-focused specification at specs/<n>-<short-name>/spec.md, plus a quality checklist. Use when the user runs /speckit-specify or asks to write or create a spec for a feature.
argument-hint: "<feature description>"
---

# Spec Kit: Specify

Write WHAT and WHY — never HOW. No languages, frameworks, APIs or database names in the spec.

## Steps

1. Feature description = $ARGUMENTS. If empty, ask for it and stop.
2. Pick the feature directory:
   - List `specs/`. Next number = highest existing `<n>-` prefix + 1 (start at 1).
   - Short name: 2–4 kebab-case words from the description (e.g. `client-crm`).
   - Create `specs/<n>-<short-name>/`. Do not create or switch git branches unless the user asks.
3. Read `.specify/templates/spec-template.md`, `.specify/memory/constitution.md` and `CLAUDE.md` for context.
4. Fill the template into `specs/<n>-<short-name>/spec.md`:
   - User scenarios with acceptance criteria that are independently testable.
   - Numbered functional requirements, each testable and unambiguous.
   - Measurable, technology-agnostic success criteria (time saved, % of bids matched, etc.).
   - Key entities (if data is involved), Assumptions, Dependencies, Edge cases, Out of scope.
   - NEVER invent company facts. Use reasonable defaults and record them under **Assumptions**. Where a choice materially changes scope, security or UX and has no sensible default, insert `[NEEDS CLARIFICATION: question]` — maximum 3 markers.
5. Create `specs/<n>-<short-name>/checklists/requirements.md` with the Specification Quality Checklist (Content Quality, Requirement Completeness, Feature Readiness — same shape as `specs/1-bid-opportunity-matcher/checklists/requirements.md`). Validate the spec against it; fix failures and re-check (max 3 passes). Record remaining issues under **Notes**.
6. If `[NEEDS CLARIFICATION]` markers remain, present each as a question with 2–4 options (table: option | implication) and update the spec with the user's answers.
7. Report the spec path, checklist status, and the next step: `/speckit-clarify` (if ambiguity remains) or `/speckit-plan`.
