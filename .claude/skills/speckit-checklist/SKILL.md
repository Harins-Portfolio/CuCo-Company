---
name: speckit-checklist
description: Generate a domain-specific requirements-quality checklist ("unit tests for English") for a feature, e.g. security, UX, data protection, integrations. Use when the user runs /speckit-checklist or asks for a review checklist for a spec.
argument-hint: "<domain, e.g. security | ux | data-protection | integrations>"
---

# Spec Kit: Checklist

Checklists test the QUALITY OF THE REQUIREMENTS, not the implementation. Every item asks whether something is written down clearly, completely and consistently — never "verify the button works".

## Steps

1. Locate the feature dir; read `spec.md` and, if present, `plan.md` and `tasks.md`.
2. Domain = $ARGUMENTS. If empty or vague, ask up to 3 short questions (domain/focus, depth: lightweight vs formal gate, audience: author vs reviewer).
3. Create `<feature>/checklists/<domain>.md` (append if it exists, continuing the IDs). Header: title, purpose, created date, feature link.
4. Group items by: Completeness, Clarity, Consistency, Measurability / acceptance criteria, Scenario and edge-case coverage, Non-functional requirements, Dependencies and assumptions, Ambiguities and conflicts.
5. Item format: `- [ ] CHK### Question about the requirement? [Quality dimension, Spec §section | Gap]`
   - Good: "Are access-control rules defined for who can view client financial data? [Completeness, Gap]"
   - Bad: "Test that login works."
   - At least 80% of items must cite a spec section or carry `[Gap]` / `[Ambiguity]` / `[Conflict]` / `[Assumption]`.
   - Soft cap of about 40 items; merge near-duplicates.
6. Report the file path, item count, focus areas, and any notable gaps found while writing it.
