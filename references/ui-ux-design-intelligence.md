# UI/UX Design Intelligence & Accessibility Standards

Apply these priorities in order whenever designing, building, or reviewing web and mobile interfaces (React, Next.js, Tailwind CSS, Vue, or HTML/CSS).

## Priority Order (1 → 10)

| Priority | Category | Mandatory Checks | Anti-Patterns to Avoid |
| :--- | :--- | :--- | :--- |
| **1** | **Accessibility (CRITICAL)** | Contrast `>= 4.5:1` normal (`>= 3.0:1` large), visible focus rings (`2–4px`), full keyboard nav, `aria-label` on icon buttons, sequential headings (`h1→h6`), `prefers-reduced-motion` | Removing focus outlines, color-only status cues, placeholder-only form labels |
| **2** | **Touch & Interaction (CRITICAL)** | Minimum `44×44px` hit targets, `>= 8px` gap between interactive targets, loading/disabled states on async buttons, inline errors near fields | Hover-only controls, zero feedback on submit, unlabelled tiny icon taps |
| **3** | **Performance (HIGH)** | Explicit `width`/`height` or `aspect-ratio` (`CLS < 0.1`), `font-display: swap`, lazy-load below-fold images, virtualize `50+` item lists | Unsized media causing layout jumps, blocking third-party scripts |
| **4** | **Visual Craft & Style (HIGH)** | Consistent design tokens, crisp SVG icons (no random emoji icons), quiet chrome + clear visual hierarchy | Generic glowing purple gradients, mixed flat/skeuomorphic surfaces, cluttered cards |
| **5** | **Layout & Responsive (HIGH)** | Mobile-first breakpoints, `viewport` meta without disabling zoom, zero horizontal overflow on desktop or mobile | Fixed pixel container widths overflowing `375px` viewports |
| **6** | **Typography & Color (MEDIUM)** | `16px+` base body font, `1.45–1.6` body line-height, semantic color tokens (`surface`, `muted`, `accent`, `danger`), restrained `2`-font pairing max | Sub-`12px` body text, low-contrast gray-on-gray, hardcoded uncoordinated hexes |
| **7** | **Motion (MEDIUM)** | `150–300ms` purposeful transitions (`transform`/`opacity` only), spatial continuity | Animating `width`/`height`/`top`, endless pulsing badges |
| **8** | **Forms & Feedback (MEDIUM)** | Visible `<label for>`, clear helper & validation messages, progressive disclosure for advanced options | Giant single-column walls of optional inputs |
| **9** | **Navigation (HIGH)** | Predictable back behavior, `<= 5` primary nav items on mobile, deep-linkable tabs/filters | Hidden or overloaded nav bars, dead-end views |
| **10** | **Charts & Data Viz (LOW)** | Clear legends, accessible tooltips, shape/pattern/label paired with color | Color-only series differentiation |

## Contrast Verification Script

Verify every foreground/background hex pair before shipping UI styles:

```powershell
python "<skill-dir>/scripts/ui_contrast_check.py" check "#E2E8F0" "#0F172A"
python "<skill-dir>/scripts/ui_contrast_check.py" check "#64748B" "#0F172A" --suggest
python "<skill-dir>/scripts/ui_contrast_check.py" palette "#0F172A" "#F8FAFC,#94A3B8,#38BDF8,#10B981"
```
