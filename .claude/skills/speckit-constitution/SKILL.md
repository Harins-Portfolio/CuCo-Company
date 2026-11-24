---
name: speckit-constitution
description: Create or amend the project constitution (.specify/memory/constitution.md) — the non-negotiable principles every spec, plan and task must respect. Use when the user runs /speckit-constitution, asks to set project principles, or the constitution is missing or belongs to another project.
argument-hint: "[principles or amendment to apply]"
---

# Spec Kit: Constitution

Maintain `.specify/memory/constitution.md` as the single source of project principles.

## Steps

1. Read `.specify/memory/constitution.md` (if present), `CLAUDE.md`, and the templates in `.specify/templates/`.
2. Check the constitution actually describes THIS project. If its project name, stack or principles clearly belong to another project, tell the user and propose replacing it rather than amending it.
3. Draft principles from the user's input ($ARGUMENTS) and the CLAUDE.md working rules. Each principle:
   - Has a short name and a 2–5 line rule using MUST / SHOULD.
   - Is testable (a reviewer could say pass/fail on a plan).
   - Never invents business facts; unknowns are marked `[NEEDS CLARIFICATION: …]`.
4. Version it with semantic versioning:
   - MAJOR: principle removed or redefined. MINOR: principle added or materially expanded. PATCH: wording only.
   - Update **Version** and **Last Amended** (today's date); keep **Ratification Date** unless creating it fresh.
5. Prepend or refresh the HTML-comment **Sync Impact Report** (version change, added/modified/removed principles, templates needing updates, follow-up TODOs).
6. Propagate: update the "Constitution Check" list in `.specify/templates/plan-template.md` so it names every current principle, and resync any existing `specs/*/plan.md` the user asks for.
7. Report the new version, what changed, files touched, and a suggested commit message (`docs: amend constitution to vX.Y.Z (...)`). Do not commit unless asked.
