# Requirements baseline and Agile plan

**Project:** Software Engineering TSIS #01 - personal portfolio website  
**Baseline date:** 2026-12-06  
**Status:** Initial planning baseline; owner review and teacher checkpoints pending.  
**Source:** Supplied assignment PDF, especially pp. 6-13, 18-35 and 43-54.  
**Provenance:** Created in an assistant-orchestrated planning exchange during this project. This is not a record of an earlier student conversation or teacher approval.

## 1. Audience and goals

The primary audience is the course assessor, who needs to inspect the website and trace its implementation to requirements, design, tests and AI-use evidence. Secondary audiences are classmates and prospective collaborators who need a readable account of the owner's education, work and interests. The owner needs to update public content without editing rendering logic.

Visitors should understand the purpose of the portfolio, find the required content categories, switch between Kazakh, Russian and English without losing their place, and use a deliberately chosen public contact channel when the owner supplies one. The assessor should be able to inspect a reproducible source package and distinguish demonstrated results from outstanding work.

## 2. Scope and boundary

The product is an original, dependency-free static website using HTML, CSS and JavaScript. A single document with stable section anchors is sufficient. Essential sections are introduction, education, learning portfolio, interests and activities, achievements, projects, future plans, contact and privacy. Navigation, controls, explanatory messages and metadata must have Kazakh, Russian and English versions. The planned deployment target is a free InfinityFree subdomain using HTTPS.

Content is stored separately from presentation. Local storage may contain only the selected language and theme. Personal data is not collected. There is no authentication, backend, analytics, visitor-upload feature or private-photo area. The absence of a contact form is an explicit scope decision: a consented public email or professional profile is preferred. Form testing must record this decision rather than invent form submissions.

The submission includes the engineering report, source/repository, AI evidence and demonstration details described in the assignment. Existing work may be archived as evidence, but generated logs must not imply events that did not occur.

## 3. Known information, assumptions and constraints

- The account display name `Ezhekhan Margulan` is unconfirmed personal information. Do not publish it as the owner's verified name without confirmation.
- Major, prior school, completed courses, hobbies, achievements, activities, future plans, public contact and photo permissions have not been supplied at this baseline.
- KBTU is named by the assignment. A claim of enrollment, degree or graduation still requires owner confirmation.
- Missing biographical facts are represented by explicit, translated disclosure statuses such as "Information has not been provided"; they must not become fictional claims. These statuses support an honest working draft and do not make the final content requirement complete.
- The website project produced in this session may be described as a current learning project. Only implemented, inspected capabilities may be claimed; unexecuted checks remain planned.
- Use no paid hosting, domain purchase, paid platform upgrade, runtime package dependency, external font or remote content API.
- Publish no home address, private identifier, phone number, grades, personal documents, secrets or other people's unapproved information.
- InfinityFree account access, a public URL, teacher reviews and independent human testing are not available at this planning stage. Completion of those activities must be supported by actual evidence.
- The assignment states a deadline of 2026-12-06 at 23:59:59 (p. 52), without specifying a timezone. This document does not invent one.

## 4. Functional requirements

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---|---|
| FR-01 | Present an introduction and clear links to every essential section, with stable section anchors. | Must | AC-01, AC-02 |
| FR-02 | Provide education fields for KBTU affiliation, major and previous school, and the other required biographical categories. Use only confirmed facts; disclose unavailable facts explicitly in a working draft. | Must | AC-03, AC-04 |
| FR-03 | Present a truthful learning portfolio and project entry for the work produced in this session, with only implemented capabilities and safe evidence links. | Must | AC-04, AC-05 |
| FR-04 | Provide complete Kazakh, Russian and English strings for essential content, navigation, controls, empty/disclosure states and metadata. | Must | AC-06 |
| FR-05 | Allow language switching from the main interface while preserving the visitor's current section; update the document language, title and description. | Must | AC-07 |
| FR-06 | Remember a valid language choice, recover from an unsupported saved value and remain usable when local storage is unavailable. | Should | AC-08 |
| FR-07 | Provide an operable small-screen navigation layout and keyboard access to all interactive elements. | Must | AC-09, AC-10 |
| FR-08 | Provide a public contact link only after the owner supplies and approves the destination. Until then, render an honest availability message without a fake address or active dummy link. A real contact method is required for final assignment completion. | Must | AC-11 |
| FR-09 | Display a concise translated privacy statement explaining public content, lack of collection/analytics and the language/theme preferences stored locally. | Must | AC-12 |
| FR-10 | Support a readable light/dark theme control, remember a valid choice where possible and honor reduced-motion preferences. | Should | AC-13 |
| FR-11 | Handle unavailable destinations, disabled JavaScript, corrupt preferences and missing optional content without false success messages or an unusable page. | Must | AC-08, AC-14 |
| FR-12 | Provide an InfinityFree-compatible release, source instructions and a verified public HTTPS deployment with no broken essential navigation or assets. | Must | AC-15, AC-16 |

## 5. Non-functional requirements

| ID | Requirement and measurement target | Planned verification |
|---|---|---|
| NFR-01 | Responsive layout: at widths 360, 768 and 1440 CSS pixels, essential content and controls remain available without horizontal page overflow. | T05 |
| NFR-02 | Usability: each essential section is accessible directly from navigation; current language and theme actions have understandable labels. | T01, T02, T06 |
| NFR-03 | Accessibility: use semantic landmarks, a logical heading hierarchy, a skip link, visible keyboard focus and accessible names. Text contrast target is at least 4.5:1 for normal text and 3:1 for large text in both themes. | T06, T07 |
| NFR-04 | Privacy: collect no visitor personal data, make no analytics requests and store no local values other than language/theme preferences. | T10, T11 |
| NFR-05 | Security: bundle no secrets, backend credentials or private data; use text-safe rendering and restrict active public contact/project links to reviewed schemes and destinations. Use HTTPS for launch. | T09, T11, T16 |
| NFR-06 | Performance: use no runtime dependencies, external fonts or required remote API calls; target a total first-party HTML/CSS/JS/SVG payload under 250 KB before compression. | T12 |
| NFR-07 | Maintainability: separate translated content from layout logic; document file structure, local-run commands and conventions; keep source and editable diagram files in the release. | T13, T20 |
| NFR-08 | Internationalization: use UTF-8, valid `kk`, `ru` and `en` document language values, matching translation keys and readable Kazakh/Cyrillic characters. Owner translation review is separately required. | T02, T03, T17 |
| NFR-09 | Dependability: unavailable storage or an invalid preference must not prevent rendering. With JavaScript disabled, show meaningful readable fallback content and a clear explanation of unavailable interactive features. | T04, T14 |
| NFR-10 | Compatibility: exercise the main flow in two genuinely available browser engines and record engine/version and evidence; unavailable engines must remain an explicit test limitation. | T15 |
| NFR-11 | Evidence integrity: each test result, review decision, commit and deployment claim must describe an observed event. Distinguish PASS, FAIL, BLOCKED, NOT RUN and NOT APPLICABLE. | T18, T19, T20 |

## 6. User stories and acceptance criteria

### US-01 - Understand and navigate the portfolio

As a visitor, I want an introduction and clear sections so that I can understand the portfolio and find information quickly.

- **AC-01:** Given a fresh page load, when I inspect the introduction and navigation, then the website purpose and all essential content categories are understandable. Maps to FR-01 and NFR-02; **T01**.
- **AC-02:** Given a navigation link, when I activate it using a pointer or keyboard, then the matching existing section is reached and the page remains usable. Maps to FR-01 and NFR-02; **T01, T06**.

### US-02 - Read truthful education and personal information

As a visitor, I want accurate biographical information so that I can distinguish supplied facts from unavailable details.

- **AC-03:** Given the education and biography sections, when I inspect all required fields, then each contains owner-confirmed content or an explicit translated disclosure status; no account name, degree, school or achievement is presented as verified without evidence. Maps to FR-02; **T08**.
- **AC-04:** Given a release proposed as complete, when the content is reviewed against the assignment, then the owner has supplied or expressly resolved required biography fields and approved publication; unresolved missing fields block the "complete" label. Maps to FR-02 and FR-03; **T08, T18**.

### US-03 - Inspect evidence of learning

As an assessor, I want a learning-project entry so that I can connect public claims with the actual source and evidence.

- **AC-05:** Given the project and learning sections, when I compare claims with the release, then each claimed capability is present and any active evidence link has an approved real destination. Maps to FR-03 and NFR-05; **T08, T09**.

### US-04 - Read my preferred language

As a Kazakh-, Russian- or English-speaking visitor, I want complete translations so that I can use the whole website in my chosen language.

- **AC-06:** Given each supported language, when I inspect all essential content, controls, disclosure messages and metadata, then matching translated strings exist and there are no untranslated keys or broken Kazakh/Cyrillic characters. Maps to FR-04 and NFR-08; **T02, T03**.
- **AC-07:** Given a visitor is at any main section, when they switch to another supported language, then the section remains identifiable, the chosen state is exposed and document language/title/description update. Maps to FR-05 and NFR-08; **T02**.

### US-05 - Keep preferences reliably

As a returning visitor, I want preferences to persist when storage works and graceful recovery otherwise.

- **AC-08:** Given a valid, corrupt or unavailable saved preference, when I load the site or select a language/theme, then a supported state renders without an uncaught error; valid selections persist when storage is available. Maps to FR-06, FR-11 and NFR-09; **T04**.

### US-06 - Navigate on a phone or keyboard

As a mobile or keyboard user, I want an accessible layout so that all essential content and controls remain usable.

- **AC-09:** Given viewports of 360, 768 and 1440 CSS pixels, when I use navigation and read each section, then no essential item is clipped and the page has no horizontal overflow. Maps to FR-07 and NFR-01; **T05**.
- **AC-10:** Given keyboard-only navigation, when I use Tab, Enter/Space and relevant menu controls, then focus is visible, every control has a useful accessible name and the skip link reaches main content. Maps to FR-07 and NFR-03; **T06, T07**.

### US-07 - Contact the owner with informed privacy choices

As a potential collaborator, I want a safe contact route and an honest explanation of data use.

- **AC-11:** Given a confirmed public contact destination, when I activate the contact link, then it uses the approved destination. Given no approved contact, when I open the contact section, then I see a translated availability message with no fabricated or broken active link; final contact completion remains blocked. Maps to FR-08; **T09, T18**.
- **AC-12:** Given the privacy section, when I compare it with storage and network behavior, then it accurately explains the public data, language/theme preferences and absence of analytics or collection. Maps to FR-09 and NFR-04; **T10, T11**.

### US-08 - Choose a comfortable visual presentation

As a visitor, I want readable themes and reduced motion so that I can use the website comfortably.

- **AC-13:** Given either theme and a reduced-motion preference, when I inspect the page and operate the theme control, then essential text remains legible, the state/action is named and nonessential motion is reduced. Maps to FR-10 and NFR-03; **T07**.

### US-09 - Recover from unavailable features

As a visitor, I want honest fallbacks so that an unavailable optional feature does not look like a successful action.

- **AC-14:** Given disabled JavaScript or missing optional content, when I load the site, then meaningful fallback information remains and no dummy submission, invented contact or false success message is displayed. Forms and authentication are explicitly out of scope and must be recorded as NOT APPLICABLE. Maps to FR-11 and NFR-09; **T14**.

### US-10 - Assess and reproduce a deployed release

As the assessor, I want a real public release and traceable evidence so that I can verify the engineering process.

- **AC-15:** Given a release directory, when it is uploaded into the correct InfinityFree document root, then its HTML, styles, scripts and assets work without a build server or runtime package install. Maps to FR-12 and NFR-06/07; **T12, T13, T16**.
- **AC-16:** Given the actual public HTTPS URL, when all languages, navigation, assets and mobile layout are checked, then results, screenshots, release identity and limitations are recorded. Without a deployed URL this criterion is BLOCKED, never PASS. Maps to FR-12 and NFR-11; **T16, T17, T20**.

## 7. Prioritized backlog and two planned iterations

The following iterations are prospective at baseline. Actual work, commits, defects and changes must be entered in a separate execution log after they occur.

| Backlog ID | Priority | Work item and mapped requirement | Iteration | Baseline status |
|---|---|---|---|---|
| B01 | P0 | Confirm public profile content and inventory; FR-02/03/08 | 1, then revisit in 2 | Awaiting owner input |
| B02 | P0 | Requirements, privacy scope and acceptance criteria; all requirements | 1 | Baseline documented; approval pending |
| B03 | P0 | Sitemap, desktop/mobile wireframes, editable UML and architecture; NFR-07 | 1 | Planned |
| B04 | P0 | Semantic section structure and original responsive styling; FR-01/07 | 1 | Planned |
| B05 | P0 | Separate three-language content and language switching; FR-02/03/04/05 | 1 | Planned |
| B06 | P1 | Theme, preference persistence and graceful fallback; FR-06/10/11 | 1 | Planned |
| B07 | P0 | Contact availability, privacy statement and safe links; FR-08/09 | 1 | Planned; contact input blocked |
| B08 | P0 | Traceability, browser/mobile/accessibility/security tests; NFR-01 through NFR-11 | 2 | Planned |
| B09 | P0 | Agent review, verified findings, fixes and regression evidence | 2 | Planned |
| B10 | P0 | Owner translation/content review and independent human test | 2 | Awaiting participants |
| B11 | P0 | InfinityFree upload, HTTPS and deployed-site checks; FR-12 | 2 | Awaiting account/hosting access |
| B12 | P0 | Release archive, report, exact AI evidence, demo details and reflection | 2 | Planned |

**Iteration 1 goal:** a locally usable, truthful prototype with complete interface translations, design source and a preserved first usable output. Exit requires a working local navigation/language flow and recorded limitations; it does not imply launch or completed personal content.

**Iteration 2 goal:** improve the prototype using observed tests and agent review, then prepare and verify the release. Exit requires corrected blocking defects, authentic independent testing, owner content/translation review and a verified HTTPS deployment. Unavailable external steps remain visible blockers.

## 8. Planned tests and traceability

All tests are **NOT RUN at this baseline** unless specifically **BLOCKED** below. A plan is not execution evidence. An execution record must include date, environment, steps, expected/observed results, status and an evidence reference.

| Test ID | Planned test | Traceability | Baseline status |
|---|---|---|---|
| T01 | Introduction, required sections and every navigation anchor | AC-01/02; FR-01; NFR-02 | NOT RUN |
| T02 | RU/KK/EN switching at every main section, selected state and metadata | AC-06/07; FR-04/05; NFR-08 | NOT RUN |
| T03 | Translation-key parity, UTF-8 and Kazakh/Cyrillic rendering | AC-06; FR-04; NFR-08 | NOT RUN |
| T04 | Persistence, unsupported saved values and denied storage | AC-08; FR-06/11; NFR-09 | NOT RUN |
| T05 | 360/768/1440 layouts, overflow and navigation | AC-09; FR-07; NFR-01 | NOT RUN |
| T06 | Keyboard traversal, focus, skip link and accessible control names | AC-02/10; FR-07; NFR-02/03 | NOT RUN |
| T07 | Themes, contrast and reduced motion | AC-10/13; FR-10; NFR-03 | NOT RUN |
| T08 | Required content inventory and claims against supplied facts/source | AC-03/04/05; FR-02/03 | BLOCKED for owner verification; draft audit can proceed |
| T09 | Contact/project link destinations, allowed schemes and missing-link behavior | AC-05/11; FR-03/08; NFR-05 | BLOCKED for real contact destination; safe fallback audit can proceed |
| T10 | Privacy wording and actual storage keys | AC-12; FR-09; NFR-04 | NOT RUN |
| T11 | Network requests, secret scan and rendering/security review | AC-12; FR-09; NFR-04/05 | NOT RUN |
| T12 | Static payload size, dependencies and asset references | AC-15; FR-12; NFR-06 | NOT RUN |
| T13 | Fresh source extraction and documented local-run procedure | AC-15; FR-12; NFR-07 | NOT RUN |
| T14 | Disabled JavaScript, optional data and explicit form/auth scope | AC-14; FR-11; NFR-09 | NOT RUN; form/auth interactions NOT APPLICABLE by scope |
| T15 | Main flow in two available browser engines | AC-02/06/09; NFR-10 | NOT RUN |
| T16 | Public HTTPS, hosting paths and deployed assets | AC-15/16; FR-12; NFR-05 | BLOCKED: no deployed URL |
| T17 | All languages, essential paths and mobile layout on public host | AC-06/16; FR-04/12; NFR-08 | BLOCKED: no deployed URL |
| T18 | Owner content/translation approval and independent-person usability session | AC-04/11; FR-02/08; NFR-11 | BLOCKED: participants/input not yet supplied |
| T19 | Agent-review finding verification and correction retests | All affected ACs; NFR-11 | NOT RUN |
| T20 | Commit/archive identity, report, AI exchanges, diagrams and demo completeness | AC-16; FR-12; NFR-07/11 | NOT RUN |

## 9. Risk register

| Risk | Impact | Response / evidence needed |
|---|---|---|
| R01 Missing owner facts or public contact | Required personal content cannot be called complete | Request factual input; use honest translated disclosure statuses during development; record unresolved fields |
| R02 Generated translations contain errors | Misleading or unusable multilingual content | Check key parity and rendering; require owner's language review; preserve corrections |
| R03 Hosting access/HTTPS is unavailable | Public launch requirements remain incomplete | Prepare a portable static package and precise upload steps; verify actual URL when access exists |
| R04 Fabricated tests, approvals or AI history | Evidence becomes unreliable | Capture only actual exchanges/actions; use explicit blocked/not-run states; no invented human tester |
| R05 Oversharing or unlicensed media | Privacy/copyright harm | Omit private details and photos; use original local visual assets; inventory licenses and permissions |
| R06 Storage or scripts fail | Preferences or interaction break | Defensive storage access and meaningful no-script fallback; execute failure tests |
| R07 Tight deadline | External verification remains unfinished | Prioritize essential content, language, accessibility and evidence; report exact blockers without claiming completion |

## 10. Teacher checkpoints and change log

| Checkpoint | Required review | Actual status | Feedback / resulting changes |
|---|---|---|---|
| CP-01 | Scope, public/private content, stories, criteria and backlog | PENDING: no teacher review recorded | None recorded |
| CP-02 | Sitemap, wireframes, UML, architecture and multilingual plan | PENDING: no teacher review recorded | None recorded |
| CP-03 | Prototype, repository and risks | PENDING: no teacher review recorded | None recorded |
| CP-04 | Traceability, tests, defects, agent review and corrections | PENDING: no teacher review recorded | None recorded |
| CP-05 | Public URL, evidence, reflection and demonstration | PENDING: no teacher review recorded | None recorded |

| Date | Actual change | Attribution |
|---|---|---|
| 2026-12-06 | Initial requirements, user stories, planned backlog, tests and honest external blockers written before implementation | Assistant-orchestrated planning exchange; no owner or teacher approval claimed |

Future checkpoint entries must record the real reviewer, date, feedback and actual changes. Do not backdate approvals or equate an AI review with teacher supervision.

## 11. Release completion gate

The full assignment is complete only when the required truthful personal content and public contact are resolved; essential content and metadata are reviewed in all three languages; the website is usable across required layouts; at least 12 applicable tests have actually run with evidence; an independent person has tested it; important agent findings have been verified and decisions documented; the actual InfinityFree HTTPS deployment has passed checks; and the four submission components identify the real release. Pending teacher checkpoints and other limitations must remain disclosed. A locally working website with missing owner facts or no public launch is a prepared draft, not a completed submission.
