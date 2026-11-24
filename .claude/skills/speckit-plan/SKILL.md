---
name: speckit-plan
description: Produce the technical implementation plan for a feature (plan.md, research.md, data-model.md, contracts/, quickstart.md) from its spec and the constitution. Use when the user runs /speckit-plan or asks how a specified feature should be built.
argument-hint: "[feature dir] [tech preferences]"
---

# Spec Kit: Plan

## Steps

1. Locate the feature dir (from $ARGUMENTS, else the most recently modified `specs/*/spec.md`). Copy `.specify/templates/plan-template.md` to `<feature>/plan.md` if it does not exist (or run `bash .specify/scripts/bash/setup-plan.sh --json <feature-dir>`).
2. Read `spec.md`, `.specify/memory/constitution.md` and `CLAUDE.md`. If the spec still has `[NEEDS CLARIFICATION]` markers that affect design, recommend `/speckit-clarify` first and ask whether to continue.
3. **Technical Context**: fill stack, libraries, structure, storage, testing, target platform, constraints and scale. Use the tech preferences in $ARGUMENTS; otherwise prefer the simplest affordable, maintainable option. Unknowns → `NEEDS CLARIFICATION`.
4. **Constitution Check**: evaluate every principle as PASS / FAIL / N/A with a one-line reason. Any FAIL must be justified in a "Complexity Tracking" table or the design changed. If the constitution clearly belongs to another project, stop and tell the user to run `/speckit-constitution`.
5. **Phase 0 — research.md**: one entry per unknown, dependency or integration: Decision, Rationale, Alternatives considered. Never assume access to APIs or accounts — record access requirements and verify claims (official docs, terms of service) where possible.
6. **Phase 1 — design**:
   - `data-model.md`: entities, fields, relationships, validation rules, state transitions.
   - `contracts/`: interface definitions (API endpoints, webhook payloads, n8n workflow inputs/outputs, DB schemas) derived from the requirements.
   - `quickstart.md`: how to run and validate the feature end to end.
   - Re-run the Constitution Check after design.
7. **Phase 2**: describe the task-generation approach only — do not create tasks.md.
8. Report the feature dir, generated files, gate results, and the next step `/speckit-tasks`.
