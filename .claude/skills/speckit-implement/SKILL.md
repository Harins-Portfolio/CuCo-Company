---
name: speckit-implement
description: Execute a feature's tasks.md phase by phase, marking tasks complete as they are done. Use when the user runs /speckit-implement or asks to build or implement a specified feature.
argument-hint: "[feature dir] [phase or task IDs]"
---

# Spec Kit: Implement

## Steps

1. Locate the feature dir (from $ARGUMENTS, else the most recent `specs/*/`). Require `tasks.md` and `plan.md`; read spec.md, data-model.md, contracts/, research.md and quickstart.md as available, plus `.specify/memory/constitution.md`.
2. **Checklist gate**: if `<feature>/checklists/` exists, count incomplete items per file and show a table (Checklist | Total | Done | Incomplete | Status). If any are incomplete, ask whether to proceed; stop if the user says no.
3. **Access gate**: list every account, API key, credential or external service the tasks need. Never assume access — ask the user to confirm each is available. The user enters secrets themselves (env vars / `.env`, never committed). Ensure `.gitignore` covers `.env`, secrets and stack-appropriate build artefacts.
4. Respect the scope in $ARGUMENTS (e.g. "phase 3" or "T005-T009"); otherwise execute all phases in order: Setup → Foundational → user stories → Polish.
   - Finish each phase before the next; run sequential tasks in order; `[P]` tasks may be batched.
   - If tests are in the task list, write them before the code they cover.
   - After completing each task, change its `- [ ]` to `- [x]` in tasks.md.
5. On a failing non-parallel task, stop, report the error with context, and suggest next steps. Do not mark it done.
6. At the end, validate against the spec's acceptance criteria and quickstart.md, then report: tasks completed, tasks remaining, verification results, and anything not verified. Do not commit unless asked.
