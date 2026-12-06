# Initial agentic implementation review

Reviewed on 6 December 2026 after the coordinating agent confirmed preservation of first usable output as commit `0a94832b5cd1de6dc466f24b5375a3392d9e7242`, tag `prototype-v0.1`, and `docs/evidence/first-usable-site.zip` with a SHA-256 manifest. No implementation file was changed during this review.

Reviewer: ChatGPT agent collaboration, GPT-6 Astra Pro (inherited UI label). This is a current-session assistant-orchestrated review, not a student, teacher or independent human usability session. The reviewer prepared the content dictionary earlier; implementation HTML/CSS/interaction code was authored by another agent. Consequently this is an independent implementation review, not an independent linguistic certification of the reviewer's own generated copy.

## Executed verification

Command: `python3 tools/check_static.py`.

The initial observed result is **18 PASS, 0 FAIL, 0 BLOCKED**, with **101,145 bytes** of uncompressed public files against the 250,000-byte budget. The exact timestamp, file hashes, commit observed at execution, per-check evidence and mappings are in `static-results.json`. PASS describes only the specific bounded static checks below. It does not contradict the source-level issues identified separately.

| Check | Observed static condition | Status |
|---|---|---|
| S01 | Required HTML, CSS, content and application files present | PASS |
| S02 | Source decodes as UTF-8; no replacement characters | PASS |
| S03 | Node syntax check of site JavaScript | PASS |
| S04 | Own content dictionary loads in a timeout-limited Node VM | PASS |
| S05 | 126 nonempty matching UI keys in RU/KK/EN; translated artifact fields | PASS |
| S06 | Literal HTML translation attributes and `t()` references resolve | PASS |
| S07 | Declared local runtime assets exist within `site/` | PASS |
| S08 | Same-document fragments resolve; IDs are unique | PASS |
| S09 | Initial semantic landmarks, language, metadata and skip link declared | PASS |
| S10 | Static controls have text/label/ARIA names; declared images have alternatives | PASS |
| S11 | No declared remote runtime resources or fetch/XHR/WebSocket/beacon calls | PASS |
| S12 | No forbidden public artifacts or selected obvious secret signatures | PASS |
| S13 | Public source payload is below 250,000 bytes | PASS |
| S14 | Configured URLs use allowed schemes; supplied email has valid basic syntax | PASS |
| S15 | Required owner fields, contact and owner-confirmation flag present | PASS |
| S16 | No selected HTML/code-evaluation sinks or inline event attributes | PASS |
| S17 | Focus styling and reduced-motion media rule declared | PASS |
| S18 | Content script precedes application script without `async` | PASS |

The S15 result reflects owner-supplied facts now present in the dictionary. It does not certify the student has reviewed generated translations. S09 and S10 establish markup declarations, not computed accessibility or layout. S12 is a selected-signature scan, not proof that every possible secret is absent.

## Findings and suggested verification

### R01 - Stale factual fallback after owner data arrived

**Priority:** Medium. **Location:** `site/index.html`, `<noscript>` and static education/life/future/contact sections; initial `<title>` and description.

**Source evidence:** The three no-script paragraphs still state that biography and public email have not been supplied. The static education, interests, activities, plans and contact blocks contain the original empty values. In contrast, `content.js` has the owner's supplied name, KBTU programme/year, prior school, billiards, volunteering, future plans and public email. JavaScript replaces the content during normal startup, so the two representations disagree.

**Reproduce/verify:** Disable JavaScript, or block `assets/content.js`, and reload. Inspect the biography, public email and head metadata. The no-script statement is already demonstrably false from the source comparison; the parent should capture the rendered failure and correction.

**Recommendation:** Populate the default Russian HTML with the approved facts and real email, update all three no-script notices to describe only unavailable interactive features, and keep initial metadata meaningful. Then retest no-JS and script-failure modes. This corrects FR-11 / AC-14 and the truthful-content part of FR-02 / AC-03.

### R02 - Custom 404 page is not connected, and nested-path recovery is fragile

**Priority:** Medium. **Location:** `tools/serve.mjs`, catch branch; `site/404.html` asset and home links; hosting configuration.

**Source evidence:** The local server returns the literal English text `404 - File not found` from its catch branch. It does not serve `site/404.html`. There is no `.htaccess` file in the reviewed public release to connect the custom error document on Apache-compatible hosting. The custom page's `assets/...` and `index.html?lang=...` URLs are relative. If that document is returned while the requested address is a nested missing path, those URLs resolve under the missing directory.

**Reproduce/verify:** Request an unknown path such as `/missing/deep-page`. Check the HTTP status, visible language content, stylesheet response and each home link. Directly opening `/404.html` does not test the missing-path flow.

**Recommendation:** Serve the custom page with HTTP 404 in the local server; configure the actual InfinityFree error document if supported; use root-relative assets and home links for this root-deployed site. Verify the hosted response separately. This addresses FR-11 and deployment error handling. Hosting behavior is not verified by this source review.

### R03 - Project filter and content categories disagree

**Priority:** Low functional/maintenance issue. **Location:** `site/assets/app.js`, `renderProjects()`; `site/assets/content.js`, project `personal-portfolio`.

**Source evidence:** The record has `category: "web"` plus `categories: ["web", "design", "engineering"]`. Filtering tests only `project.category === state.filter`, so its additional declared categories never take effect. The interface exposes Design and Engineering filters.

**Reproduce/verify:** Select Design and Engineering. The current filter expression excludes the project despite its additional categories. The parent should decide whether primary-only or multiple-category filtering is intended.

**Recommendation:** Either include `project.categories` in the membership test, or remove the unused multiple-category contract and expose only intended filters. Do not add fabricated projects to fill empty categories. Retest selected state, empty-state behavior and switching language while a filter is active.

### R04 - Localized title has two competing authorities

**Priority:** Low maintainability. **Location:** `site/assets/app.js`, `renderInterface()` and `renderProfile()`.

**Source evidence:** `renderInterface()` sets `document.title` from the translated `metaTitle`, but `renderProfile()` immediately replaces it with name plus `siteSubtitle`. The newly authored personal metadata title containing the programme is therefore unused for a confirmed owner. Both resulting titles are meaningful; this is not an accessibility failure.

**Recommendation:** Choose one source of page-title truth, preferably the content dictionary or a clearly documented single formatter. Verify all three actual titles and the initial HTML title after changes.

### R05 - Small control and reading text merits a readability pass

**Priority:** Usability recommendation, not a claimed WCAG failure. **Location:** `site/assets/styles.css`, `.language-button` at the 420px breakpoint, `.field label`, `.field-hint`, `.site-nav > a` and several prose rules.

**Source evidence:** With the default 16px root font, `.language-button { font-size: .57rem }` is about 9.12 CSS pixels. Field labels at `.77rem` are about 12.32px and hints at `.69rem` about 11.04px. The global body size alone does not establish that the rendered controls and prose are comfortably readable.

**Recommendation:** Inspect the real 360px layout and enlarge task-critical controls/labels toward 14px and normal reading text toward 16px while preserving wrapping. Recheck overflow and keyboard focus after any adjustment. This is a design refinement; no numerical font-size WCAG violation is asserted.

## Browser verification item, not a confirmed defect

The small-screen navigation click handler calls `closeMenu()` and hides the menu immediately after a link is activated. Confirm in the available browsers that focus moves to a useful destination rather than being lost with the hidden link. If behavior is poor, focus a temporary `tabindex="-1"` target heading/section or another deliberate destination. Source inspection alone does not establish the browser's actual fragment-focus behavior.

## Positive implementation observations

Text nodes and `textContent` are used for public content and drafts. Public links pass through an HTTPS allowlist and new-tab links receive `noopener noreferrer`. Email destinations are confirmed and validated separately from visitor input; subject/body values are encoded. The form uses local transient state, exposes literal text, and makes no send-success claim. Storage reads/writes/removals are guarded and restricted in the code to two preference keys. Clipboard success is reported only after the promise resolves, and denied clipboard access has an honest manual-copy fallback. No authentication or sensitive-media protection is simulated.

## Remaining limits

The parent owns browser execution, screenshots and finding verification. Public InfinityFree HTTPS checks, two-engine behavior, computed contrast, mobile overflow, actual keyboard outcomes, clipboard permission behavior, the owner's translation review and another person's usability session are not established by this document. No public launch is claimed. Preserve this initial review and its source identity when recording fixes; use a separate final-results path for later verifier runs or retain a copy of the initial JSON first.
