---
name: speckit-clarify
description: Find underspecified areas in a feature spec and resolve them with up to 5 targeted questions, writing the answers back into spec.md. Use when the user runs /speckit-clarify or wants to de-risk a spec before planning.
argument-hint: "[feature dir or focus area]"
---

# Spec Kit: Clarify

## Steps

1. Locate the feature: use $ARGUMENTS if it names a `specs/` folder; otherwise use the most recently modified `specs/*/spec.md`. Confirm with the user if more than one is plausible.
2. Scan the spec for ambiguity across: scope and out-of-scope, user roles, data/entities and lifecycle, non-functional needs (performance, security, privacy, access control), integrations and external dependencies, edge cases and failure handling, terminology, completion signals and measurable criteria. Mark each Clear / Partial / Missing.
3. Build a prioritised queue of at most 5 questions — only ones whose answer changes architecture, data model, tasks, testing or compliance. Each must be answerable by multiple choice (2–5 options in a table with implications, your recommendation first) or a short answer of 5 words or fewer.
4. Ask ONE question at a time. After each answer:
   - Add it under `## Clarifications` → `### Session YYYY-MM-DD` as `- Q: … → A: …`.
   - Apply it to the relevant section (requirements, entities, success criteria, edge cases) and remove any contradicted text or resolved `[NEEDS CLARIFICATION]` marker.
   - Save the spec immediately.
5. Stop when the queue is empty, the user says "done", or 5 questions have been asked.
6. Report: questions answered, sections touched, a coverage table (category → Resolved / Deferred / Clear / Outstanding), and recommend `/speckit-plan` or another clarify pass.
