# Web Research & Headless Browser Verification

Combine token-efficient search and source verification with visual/DOM browser checks when working with external docs or live web applications.

## 1. Search Strategy (Token-Efficient & Multi-Source)

Choose the query pattern based on what you need:

- **Targeted Documentation / API Lookup:** Use narrow, high-signal queries (`"<library>" "<exact symbol or error>" site:official-docs` or official release year). Prefer primary docs and repositories over secondary blog summaries.
- **Semantic / Exploratory Research:** Run 2–4 complementary queries (conceptual overview + exact implementation details + limitations/benchmarks) in parallel, then cross-check claims across independent sources.
- **Clean Extraction over Raw Scraping:** Avoid dumping raw HTML boilerplate into context. Extract main content, code snippets, exact version numbers, and dates, and discard navigation/ads.
- **Citation Discipline:** Report exact figures, versions, and behaviors directly observed in fetched results; never extrapolate missing numbers or unvisited pages.

## 2. Live Browser Automation & UI Verification

When inspecting JavaScript-rendered sites, testing local dev servers, or automating multi-step web flows:

### Verification Checklist
1. **Network & Console Health:** Confirm HTTP `200` on the document and all static assets (CSS, JS, images, fonts) with **zero** uncaught exceptions or console errors.
2. **Interactive State Testing:** Exercise real user interactions (click flows, form validation, modals, drawers, tabs, keyboard navigation, zoom/reset shortcuts).
3. **Visual & Responsive Inspection:** Capture and visually inspect screenshots across desktop (`1280×720+`) and mobile (`375×812`) viewports for text clipping, contrast, overlapping controls, or horizontal scrollbars.

### Safety Boundaries
- Never attempt to bypass, solve, or automate CAPTCHAs, anti-bot verification gates, or payment checkouts; pause and let the user complete them directly.
- Never assume unrendered or blocked pages succeeded—report exact errors or blocks honestly.
- Confirm before performing irreversible actions on live external accounts (publishing, deleting, purchasing, or sending messages).
