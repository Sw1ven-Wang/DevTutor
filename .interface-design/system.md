# DevTutor Design System

## Direction

**Personality:** Precision & Calm — an architectural drafting table meets a source-code folio reader.
**Human & Task:** Software engineers studying real GitHub repositories and preparing for target roles (JDs), tracing verified explanations to pinned commit lines, organizing modules, and recording reflective practice inside a focused desktop application.
**Foundation:** Warm stone-paper (Light) / Charcoal inkwell (Dark) — single neutral-warm hue family shifting only lightness across elevation levels.
**Depth:** Hairline low-opacity `rgba` borders + whisper-quiet tonal surface shifts for workspace chrome; subtle layered shadows reserved strictly for elevated interactive surfaces (focused composer, command palette, detail dialogs).
**Signature:** Synchronized Citation-to-Folio Split-Pane & Margin Anchor System — verified claims carry a pine margin rule and monospace `file:L1–L2` citation chips that dock open a pinned-commit Source Folio Inspector beside the conversation, paired with a native desktop app shell (44px titlebar, `⌘K` command palette, 28px status bar).

## Tokens

### Spacing
Base: `4px`
Scale: `4, 8, 12, 16, 20, 24, 32, 48`

### Surfaces & Ink (Light — Cotton Rag Paper)
```css
--folio-canvas:       #f7f6f2;   /* App canvas & sidebar (unified) */
--folio-surface:      #ffffff;   /* Cards, active composer, elevated sheets */
--folio-surface-sub:  #f2f1ec;   /* Subtle secondary container, hover fill */
--folio-inset:        #efeee8;   /* Recessed inputs, search wells, code headers */
--folio-code-bg:      #161b18;   /* Pinned source code viewer */
--folio-code-gutter:  #1c231f;   /* Sticky line-number gutter */

--ink-primary:        #171c19;   /* Primary headings & key values */
--ink-secondary:      #46504b;   /* Body prose & secondary titles */
--ink-tertiary:       #6b7570;   /* Labels, timestamps, supporting hints */
--ink-muted:          #919b96;   /* Placeholders, disabled, hairline icons */

--rule-subtle:        rgba(23, 28, 25, 0.08);
--rule-default:       rgba(23, 28, 25, 0.13);
--rule-emphasis:      rgba(23, 28, 25, 0.22);

--pine-accent:        #1f5143;   /* Primary actions, verified citations, active nav */
--pine-accent-hover:  #173e33;
--pine-tint:          rgba(31, 81, 67, 0.08);
--pine-ring:          rgba(31, 81, 67, 0.24);

--ochre-gap:          #946016;   /* Evidence gaps, draft plans, warnings */
--ochre-tint:         #faf3e4;
--crimson-stop:       #a63730;   /* Interrupted/failed runs, errors */
--crimson-tint:       #fdf1f0;
```

### Surfaces & Ink (Dark — Charcoal Inkwell)
```css
--folio-canvas:       #121413;
--folio-surface:      #191c1a;
--folio-surface-sub:  #202422;
--folio-inset:        #0d0f0e;
--folio-code-bg:      #0e1110;
--folio-code-gutter:  #141816;

--ink-primary:        #eceee9;
--ink-secondary:      #b6beb9;
--ink-tertiary:       #848f89;
--ink-muted:          #5c6660;

--rule-subtle:        rgba(236, 238, 233, 0.07);
--rule-default:       rgba(236, 238, 233, 0.12);
--rule-emphasis:      rgba(236, 238, 233, 0.20);

--pine-accent:        #6ab89b;
--pine-accent-hover:  #7ec7ac;
--pine-tint:          rgba(106, 184, 155, 0.12);
--pine-ring:          rgba(106, 184, 155, 0.28);

--ochre-gap:          #d9a14a;
--ochre-tint:         rgba(217, 161, 74, 0.12);
--crimson-stop:       #e06c65;
--crimson-tint:       rgba(224, 108, 101, 0.12);
```

### Radius (Concentric Scale)
- Control / Badge / Input: `6px`
- Card / Nav item / Code block: `10px`
- Composer / Dialog / Command Palette: `14px` (nested inner controls `8px` with `6px` padding → concentric)

### Typography
- UI Sans: `"Instrument Sans", "PingFang SC", "Microsoft YaHei", "Desk Chinese", system-ui, sans-serif`
- Code & Evidence Mono: `"JetBrains Mono", "SF Mono", ui-monospace, Consolas, monospace`
- Ratio (~1.25 on 14px base): `11px` (meta/kbd) · `12px` (labels/captions) · `14px` (body) · `16px` (section/card title) · `20px` (view title) · `26px` (desk entry heading)
- Weights: `400` body, `500` controls/labels, `600` headings/values
- Numeric discipline: `font-variant-numeric: tabular-nums` on counts, line numbers, model call budgets, module ordinals.

### Motion
- Fast ease-out: `cubic-bezier(0.23, 1, 0.32, 1)` under `220ms`
- Press feedback: `transform: scale(0.97)` on `:active`
- Only `transform` and `opacity` animated; zero animation on keyboard-repeated palette/nav actions; full `prefers-reduced-motion` support.

## Patterns

### App Shell
- Topbar: `44px` height, `window-controls-overlay` drag-safe padding, compact breadcrumb/view title left, `⌘K` palette button + theme toggle + refresh right.
- Sidebar: `240px` width, unified `--folio-canvas` background separated by `1px solid var(--rule-subtle)`, collapsible (`⌘B`).
- Bottom Status Strip: `28px` height, loopback service dot, active model, live job pulse, keyboard hints, optional Install App button.
- Source Folio Split-Pane: `440px` (expandable to `580px`) docked right pane with commit metadata, highlighted pinned lines, sticky line-number gutter, copy snippet, GitHub commit link, and SHA-256 verification details.

### Button Primary
- Height: `36px` (`32px` compact in toolbars)
- Padding: `0 14px`
- Radius: `6px`
- Font: `13px / 500`
- Background: `--pine-accent`, hover `--pine-accent-hover`, `:active` `scale(0.97)`

### Citation Anchor Chip
- Height: `26px`, Padding: `0 8px`, Radius: `6px`
- Font: `12px` monospace `tabular-nums`
- Border: `1px solid var(--rule-default)`, Background: `--folio-surface-sub`
- Active state (currently inspected in Source Folio): `--pine-tint` fill + `--pine-accent` border and ink.

### Composer
- Elevated `--folio-surface`, `1px solid var(--rule-default)`, `14px` radius, soft 3-layer elevation shadow in light mode / single hairline ring in dark mode.
- Focus ring: `0 0 0 3px var(--pine-ring)` + `--pine-accent` border.
- Toolbar: segmented agent selector (`自动` / `协调` / `教学`), AI toggle pill, send icon button (`32×32`, `8px` radius).

## Decisions

| Decision | Rationale | Date |
|----------|-----------|------|
| Unified sidebar canvas | Prevents "sidebar world vs content world" fragmentation; creates a calm desktop studio frame | 2026-11-30 |
| Remove dark-green hero banner | Lets the composer be the single unmistakable focal point on fresh launch | 2026-11-30 |
| Synchronized Citation-to-Folio split pane | DevTutor's core value is source-grounded traceability; active citation connects prose to pinned code | 2026-11-30 |
| 14px base body (up from 9–12px legacy) | Essential readability for long technical explanations and CJK/code mixed prose | 2026-11-30 |
| Native desktop wrapper + WCO PWA | Delivers true standalone application ergonomics (`careerforge app`, `⌘K`, status bar) without Electron bloat | 2026-11-30 |
