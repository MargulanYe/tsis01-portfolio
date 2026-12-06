# Design and architecture

Design baseline: 6 December 2026. Prepared in the current assistant-orchestrated development session. Owner review and teacher design approval are pending. This document describes the intended implementation; execution evidence belongs in the test and release records.

## Source and scope

The controlling source is the supplied *Lesson #14 - Software Engineering - TSIS #01* PDF: requirements and planning (pp. 18–19), content ethics (pp. 20–21), design (pp. 22–23), implementation (pp. 24–25), language support (pp. 26–27), testing (pp. 28–29), agentic review (pp. 30–31), and deployment (pp. 32–33). The site presents a student's public profile and verifiable learning evidence. It must be deployed on an InfinityFree free subdomain. A functioning local prototype does not satisfy the public HTTPS launch requirement.

The account display name “Ezhekhan Margulan” is available in the conversation context but has not been confirmed by the owner. The working visual direction is “FIELD NOTES / MARGULAN”; this is a design label, not a confirmed publication identity. KBTU, the degree programme, year, previous school, hobbies, awards, extracurricular activities, and career intentions all require owner confirmation. The assignment is not evidence that the owner personally has any particular qualification or achievement.

## Sitemap and section responsibilities

The site uses one document and stable fragment links. Section IDs do not change when the language changes. This supports direct links, browser history, keyboard navigation, and a simple free-hosting deployment.

| Fragment | Responsibility | Key content or interaction |
| --- | --- | --- |
| `#home` | Introduce the public profile | Confirmed name, concise introduction, language selector, link to work |
| `#about` | Education and profile | KBTU and major if confirmed, previous school if approved, content-disclosure status |
| `#learning` | Learning portfolio | Accurate descriptions of demonstrated work and learning evidence |
| `#projects` | Project evidence | Project cards, category filters, safe links where available |
| `#life` | Life outside coursework | Interests, achievements and activities supplied by the owner |
| `#future` | Future direction | Owner-approved study and career intentions |
| `#contact` | Contact | Public contact links and local email-draft helper |
| `#privacy` | Privacy statement | Publication boundaries, local storage, contact behaviour, hosting logs |

The desktop header contains brand, concise section navigation and a visible language selector. On small screens a menu button exposes the same anchors. The language selector remains reachable independently of the collapsed section menu. A skip link targets the main content. The footer provides privacy, return-to-top and release information that has actually been verified.

## Visual system and wireframes

The design uses an ivory paper surface, near-black body text, cobalt links and controls, thin rules, generous margins and a large typographic introduction. Restrained orange may mark a genuine status; colour is never the only status indicator. Monospaced labels identify sections and project metadata, while system sans-serif fonts handle body text and headings. The layout should look like a personal engineering notebook without borrowing another person's page composition, portrait, credentials or statistics.

Desktop uses a broad introduction with a smaller contextual panel, a two-column education/learning arrangement, and a project grid. Mobile follows the same reading order in one column. Section numbers are decorative and excluded from accessible names when redundant. Text remains readable at 200% zoom and layout must work at a 320 CSS-pixel viewport without horizontal scrolling. Long Kazakh and Russian labels must wrap naturally.

The wireframes are editable original vector files: `wireframe-desktop.svg` and `wireframe-mobile.svg`. They describe layout intent, not screenshots of an implemented or deployed site. `sitemap.mmd`, `sequence.mmd` and `component.puml` are editable diagram sources. All boxes and connectors were created for this project.

## Runtime structure

Use semantic HTML, a small stylesheet and browser JavaScript, with no framework, package manager, runtime CDN or server build requirement. A proposed source structure is:

```text
site/
  index.html          semantic page and useful default content
  assets/styles.css   tokens, layout, components and responsive rules
  assets/content.js   public profile and RU/KZ/EN dictionaries
  assets/app.js       navigation, localization and interactions
  assets/             original local icons or illustrations, if used
docs/design/          design record, editable diagrams and wireframes
```

The implementation may use equivalent filenames, but documentation and diagram labels must be updated to match the final repository. Content is separate from DOM behaviour. User-supplied content is inserted with `textContent` or safe DOM construction. Avoid arbitrary HTML interpolation, `eval`, inline event handlers and third-party scripts. External links must use approved `https:` URLs or a validated `mailto:` destination. A new-tab link must include the appropriate `rel` value.

The only application storage is optional browser `localStorage` for language and theme. Wrap reads and writes in error handling so denied or unavailable storage cannot break the page. Keep form content in memory only. Do not store drafts, addresses, visitor identifiers, analytics or private owner data. The hosting provider may process routine access logs; the site must not claim that no data is ever processed by the host.

## Localization contract

The UI language codes are `ru`, `kk` and `en`; Kazakh is `kk` in HTML language metadata, while a visible control may say “ҚАЗ”. Dictionaries must have matching keys for navigation, headings, body text, card metadata, field labels, validation messages, button text, empty states, title and meta description. UTF-8 is declared in HTML and used in every source file.

At startup, select a valid language from the URL parameter if supported, otherwise a saved preference, otherwise the declared default. Never trust an unknown stored or URL value. For each change:

1. Validate the requested code against the three supported languages.
2. Apply the matching dictionary to text and accessible labels.
3. Update `document.documentElement.lang`, document title and description.
4. Mark the active language button using `aria-pressed` or an equivalent valid pattern.
5. Preserve the current hash, focused control, project filter and content order.
6. Save the preference if storage permits; continue normally if it does not.

Buttons show the language names or unambiguous abbreviations with translated accessible names. Language switching must not unexpectedly scroll to the top. Translation review by the student is an independent acceptance step; generated text cannot be described as owner-reviewed until that happens.

## Local interactions and failure states

The project filter uses real buttons with an exposed selected state. Filtering must keep the layout predictable, announce result counts through a polite status region, and show a translated empty state. It changes only what is visible; it does not manufacture project completion or skill claims. Initially the portfolio can accurately describe the website being built in this session, using its real current status.

The contact helper prepares an email draft. Its labels must say that it opens an email application and that the site does not send or save the message. Use explicit name/subject/message labels, sensible maximum lengths, trimmed required fields and translated inline validation. Encode the subject and body for a `mailto:` URL and never allow form fields to change the destination. Do not include a fabricated email address. If the owner has not supplied a public contact destination, show an honest unavailable state and keep the form action disabled; this is an unresolved requirement, not a passing contact test. A copy-draft fallback may be offered only with a visible success/failure status and no promise of delivery.

The mobile menu exposes `aria-expanded` and `aria-controls`, closes after selection and on Escape, and returns focus appropriately. Keyboard focus is visible. Respect `prefers-reduced-motion`; avoid essential scroll animation and auto-playing media. The default HTML should show useful content if JavaScript fails, with an honest explanation for unavailable dynamic features. Do not claim offline or no-JavaScript support for every language unless it is tested.

## Design decisions and trade-offs

| ID | Decision | Rationale | Trade-off and mitigation |
| --- | --- | --- | --- |
| DD-01 | Use a single static page with stable anchors | Simple InfinityFree upload, modest attack surface and clear section continuity | The document can become long; concise navigation, headings and return links reduce scanning effort |
| DD-02 | Keep translations in local content dictionaries | One consistent structure and no translation-service dependency at runtime | Every key needs three reviewed translations; add key-parity checks and live language tests |
| DD-03 | Use system fonts and original geometric graphics | Reliable Cyrillic/Kazakh coverage with no third-party requests, licensing friction or font downloads | Less typographic uniqueness; establish identity through hierarchy, spacing, colour and original composition |
| DD-04 | Use an email-draft helper instead of a server contact form | No server credentials, message database, spam endpoint or misleading send result | Requires the visitor's email application and a confirmed destination; describe this honestly and test the generated URI |
| DD-05 | Exclude authentication and sensitive media | Public portfolio scope does not need private accounts or a fabricated login screen | Private galleries cannot be hosted in this design; omit them entirely |
| DD-06 | Store only language/theme preferences locally | Convenience without visitor accounts or tracking | Storage may be blocked or cleared; guard access and keep all features usable without persistence |

An externally hosted font was considered but is unnecessary for this release: it would create a runtime network dependency and an additional privacy/licensing review. It is excluded from the design baseline. There is no claim that another reviewer accepted or rejected this decision.

## Content inventory and permissions

| Item | Source / owner | Classification | Publication status |
| --- | --- | --- | --- |
| Name and biography | Site owner; account display name is unconfirmed | Public only with confirmation | Awaiting approved spelling and text |
| University, major, year and previous school | Site owner | Public or omitted by owner | Awaiting facts and publication choice |
| Interests, achievements, activities and plans | Site owner | Public or omitted by owner | Awaiting facts; do not invent |
| Current website project | Repository, test records and this session | Public technical evidence | Describe only work that actually exists |
| Email and professional profiles | Site owner | Public contact channel | Awaiting approved destination |
| Photographs, certificates and third-party portraits | None supplied | Omitted | No consent or copyright assumptions |
| Decorative shapes, wireframes and diagrams | Created for this project | Public original project assets | May be included with source |
| Fonts | Browser/system font stack | Installed client resources | No redistributed font files |
| Third-party code/components | None planned | Not applicable | Reassess if any are introduced |
| Private identifiers, address, phone, grades and documents | Not collected | Private / omitted | Do not add to repository or public site |

The eventual project licence must distinguish source-code licensing from ownership of personal text or later-added photographs. Do not assign rights to third-party content merely because it appears in a project folder.

## Review and implementation handoff

Before release, align these intended component names with the actual source, run mobile and desktop checks, verify all three translations, inspect keyboard navigation and contrast, confirm every external link, review all public facts with the owner, and test the hosted HTTPS address. Record actual outcomes in the test evidence rather than checking boxes prospectively. Teacher checkpoints, human user testing, deployment and student reflection remain separate verifiable activities.
