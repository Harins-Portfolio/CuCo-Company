---
name: speckit-analyze
description: Read-only consistency analysis across spec.md, plan.md and tasks.md (and the constitution) that finds gaps, duplication, ambiguity and coverage holes before implementation. Use when the user runs /speckit-analyze or asks to check spec/plan/tasks consistency.
argument-hint: "[feature dir]"
---

# Spec Kit: Analyze

STRICTLY READ-ONLY: do not modify any file. Offer remediation edits only after the user approves.

## Steps

1. Locate the feature dir; require `spec.md`, `plan.md` and `tasks.md` (tell the user which command to run if one is missing). Load `.specify/memory/constitution.md`.
2. Build an inventory: requirements (stable keys such as FR-001 or slugs), user stories, success criteria, tasks (mapped to requirements/stories), constitution principles.
3. Detect (max 50 findings):
   - **Duplication** — near-duplicate requirements.
   - **Ambiguity** — vague adjectives (fast, secure, intuitive) without metrics; leftover placeholders, TODOs or NEEDS CLARIFICATION.
   - **Underspecification** — requirements without a measurable outcome; stories without acceptance criteria; tasks referencing undefined files or entities.
   - **Constitution alignment** — any conflict with a MUST principle is CRITICAL.
   - **Coverage gaps** — requirements with zero tasks; tasks with no requirement or story.
   - **Inconsistency** — terminology drift, entities in the plan but not the spec, contradictory tech choices, task ordering errors.
4. Severity: CRITICAL (constitution violation, core requirement uncovered) / HIGH / MEDIUM / LOW.
5. Output a Markdown report:
   - Findings table: ID | Category | Severity | Location | Summary | Recommendation.
   - Coverage table: Requirement | Has task? | Task IDs | Notes.
   - Metrics: total requirements, total tasks, coverage %, ambiguity count, critical count.
   - Next actions: if CRITICAL issues exist, recommend resolving them before `/speckit-implement`, naming the command to run.
6. Ask: "Would you like me to suggest concrete remediation edits for the top N issues?"
