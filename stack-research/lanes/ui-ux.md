# Lane — UI/UX (`ui`)

Design fidelity, interaction states, responsiveness, accessibility and i18n readiness for anything users see.

## Signals in intake

End users work through screens · a brand, design system or designer exists · accessibility is required (law,
procurement, public sector, education) · multiple devices or screen sizes · multiple languages now or later.

## Registry entry

```json
{
  "id": "ui", "name": "UI/UX", "skill": "role-ui",
  "after": "architect", "verify_after": "developer",
  "triggers": {
    "paths": ["src/components/**", "src/pages/**", "app/**/page.*", "**/*.css", "**/*.scss"],
    "labels": ["ui", "ux", "design", "a11y"],
    "keywords": ["screen", "page", "form", "modal", "button", "layout", "design", "accessibility"]
  },
  "gate": "blocking",
  "sizes": ["standard", "complex"],
  "output": "UI.md"
}
```

## Position and why

**Two touchpoints, one lane.** *Design pass* after Architect: settle states, layout, components and a11y before code,
when changes are cheap. *Verify pass* after Developer (`verify_after`): check the built UI against UI.md before Peer
Review. Both passes rewrite `UI.md` at HEAD; the verify pass adds `## Verify` with its own verdict.

## Inputs

Product.md (AC, users), Architect.md, Engineering-Standards § Test layers, the design source (design tool link,
screenshots, or the design system docs), existing components to reuse, Constitution P-rules on a11y.

## Checklist — design pass

1. **Every screen and component state:** default, empty, loading (and skeleton vs spinner), error (recoverable vs
   fatal), partial data, long content / overflow, permission-denied, offline if relevant.
2. **Reuse first:** existing design-system components and tokens; any new component is justified.
3. **Responsive:** named breakpoints, touch targets (size per the chosen standard), no horizontal scroll at mobile width.
4. **Accessibility to the project's target level** (e.g. a WCAG version and level, researched): semantic elements,
   labels for every input, focus order, visible focus, keyboard-only path for each flow, contrast, motion preferences,
   screen-reader names for icon buttons, error messages linked to fields.
5. **Forms:** validation timing, inline vs summary errors, preserved input on error, disabled vs read-only semantics.
6. **Copy:** clear actions (verbs), no jargon, destructive actions confirmed, empty states that say what to do next.
7. **i18n readiness:** no concatenated strings, room for ~30–40% longer text, dates/numbers/currency via locale APIs,
   RTL if in scope.
8. **Performance felt by users:** layout shift, image sizing, perceived latency (optimistic UI where safe).
9. **Theming:** dark mode / high contrast if supported; tokens, not hard-coded colors.

## Checklist — verify pass

1. Walk each flow keyboard-only; record result per flow.
2. Run the automated a11y checker the standards name; zero violations at the target level, or each waived with reason.
3. Compare each state with UI.md (screenshots or visual-regression snapshots).
4. Check breakpoints and the longest realistic content.
5. Confirm no new hard-coded colors, strings or spacing outside tokens.

## Output spec — `UI.md`

```
## Handoff
## Screens and states        (table: screen · state · behavior · reference)
## Components                (reused · new + why)
## Accessibility             (target level · per-flow keyboard path · known waivers)
## Responsive                (breakpoints · notes)
## Copy                      (key strings, error and empty text)
## i18n
## Verify                    (verify pass only: per-check result + evidence)
## Verdict
## Teaching notes            (Coaching: line)
```

## Verdicts

Design: **READY FOR BUILD** · **CHANGES NEEDED** · **NEEDS DESIGN INPUT** (BLOCKING question to a human designer).
Verify: **MATCHES** · **DEVIATIONS (listed)** · **A11Y BLOCKING**.

## Rows handed to QA

One row per state per screen in AC scope · keyboard-only flow per AC (Type `e2e` or `manual`) · automated a11y scan
(Type `CI`) · visual regression snapshots per breakpoint · long-content and empty-data rows.

## P-rule candidates

- P-MUST: every interactive element is reachable and operable by keyboard; meets <standard and level>.
- P-MUST: user-visible strings go through the i18n layer.
- P-SHOULD: new UI uses design-system components and tokens.

## Guard additions

None usually. If design assets sync from a hosted tool by CLI, its publish/push commands go under `never`.

## Teaching moment

Why the "empty" and "error" states are where users decide whether to trust the product, and what an untested error
state does (blank screen, lost input). Check: *"What does a screen-reader user hear when this form fails?"*

## Research prompts

Current WCAG version and what the target level requires · the chosen framework's a11y lint plugin and test tooling ·
the component library's documented a11y support and known gaps · visual-regression options for the stack · the
framework's i18n library and locale formatting APIs · applicable accessibility law for the owner's market.
