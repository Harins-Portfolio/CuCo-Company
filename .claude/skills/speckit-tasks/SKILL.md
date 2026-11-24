---
name: speckit-tasks
description: Generate an ordered, dependency-aware tasks.md from a feature's plan and spec, organised by user story. Use when the user runs /speckit-tasks or asks to break a plan into tasks.
argument-hint: "[feature dir]"
---

# Spec Kit: Tasks

## Steps

1. Locate the feature dir (from $ARGUMENTS, else the most recent `specs/*/`). Require `plan.md` and `spec.md`; if plan.md is missing, tell the user to run `/speckit-plan` and stop. Also read `data-model.md`, `contracts/`, `research.md` and `quickstart.md` if present.
2. Use `.specify/templates/tasks-template.md` and write `<feature>/tasks.md`.
3. Organise by phase:
   - Phase 1 Setup (project init, tooling, accounts/credentials checklist).
   - Phase 2 Foundational (blocking prerequisites shared by all stories).
   - Phase 3+ one phase per user story, in spec priority order — each story independently testable, with its goal and independent test stated at the top.
   - Final phase: Polish and cross-cutting (docs, security review, quickstart validation).
4. Task format, strictly: `- [ ] T### [P?] [US#?] Description with exact file path`
   - `[P]` only when the task touches different files and depends on no incomplete task.
   - `[US#]` on every user-story task; never on Setup, Foundational or Polish tasks.
   - Include test tasks only if the spec or the user asks for tests.
   - Map every entity, contract and requirement to at least one task.
5. Add a **Dependencies** section (phase/story order), **Parallel Execution** examples, and an **MVP scope** note (usually User Story 1).
6. Report: path, total tasks, tasks per story, parallel opportunities, MVP scope, and the next step `/speckit-analyze` or `/speckit-implement`.
