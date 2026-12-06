# Content schema and translation handoff

Created on 6 December 2026 during the current assistant-orchestrated development session. Updated later in the same session with the owner's explicit answers; see `owner-supplied-facts.json`. Initial missing-data state remains preserved in exchange-03 and repository history.

## Canonical file

`site/assets/content.js` is the single editable content source. It assigns `window.PORTFOLIO_CONTENT`. Load it before the UI script using a local script element. It requires no network request, package or framework. The companion `key-inventory.json` lists all 126 UI keys.

The supported BCP 47 page-language tags are `ru`, `kk` and `en`. A Kazakh selector may display `KZ`, but `document.documentElement.lang` must be `kk`.

## Top-level objects

| Property | Shape | Purpose |
|---|---|---|
| `profile` | object | Owner-provided facts only; supplied facts confirmed, translated prose awaiting review. |
| `ui` | `{ru: dictionary, kk: dictionary, en: dictionary}` | Labels, errors, accessible names, metadata and shared prose. All languages use exactly the same keys. |
| `projects` | array | Inspectable project descriptions. Currently one record for this website. |
| `learning` | array | Three learning artifacts from this project, explicitly separate from completed university subjects. |

## Profile fields

| Field | Accepted value | Current value |
|---|---|---|
| `ownerConfirmed` | Boolean indicating that the facts come from the owner; not a claim of translation approval | `true` for the supplied facts |
| `displayName` | `{ru: string or null, kk: string or null, en: string or null}` | Ежехан Маргулан / Ежехан Марғұлан / Yezhekhan Margulan |
| `university`, `major`, `school` | String shared between languages, or translated object with `ru`, `kk`, `en` | Translated objects: KBTU, Information Systems (IT / IS), Lyceum No. 178 in Almaty |
| `year` | Number, string, or translated object | `3` |
| `email` | Owner-approved public email string | `ezhekhanmargulan@gmail.com` |
| `socials` | Array of `{label: string or translated object, url: https URL}` | `[]` |
| `interests`, `achievements`, `activities`, `future` | `{ru: string[], kk: string[], en: string[]}` | Billiards; school-completion milestone; volunteering; bachelor completion then master study |
| `introduction` | `{ru: string, kk: string, en: string}` | First-person introduction based only on the supplied facts; also used in localized hero copy |

The owner has now supplied the three name spellings, study programme and year, prior school, billiards interest, volunteering experience, study plans and public email. Use these explicit facts instead of the earlier account-display-name assumption. No course list, award, external project, professional experience or volunteering organization/date was supplied, so none is invented. The school completion is labeled as an educational milestone.

### Rendering rules

1. Resolve a multilingual field with the active language. Do not silently replace a missing translation with another language. Show `ui.notProvided` or `ui.detailsPending` during the review build and treat this as a publication blocker.
2. If no confirmed display name is present, use `ui.siteName`. The interface must not invent a name from an account label.
3. Render text through `textContent`, not unescaped `innerHTML`.
4. Accept only `https:` URLs in public social/project links and validated email addresses for `mailto:`. A `null` link means no link is rendered, not `href="#"`.
5. Personal details can be genuinely omitted for privacy, but a category required by the assignment is not complete merely because an empty state renders correctly. Record the unresolved requirement.
6. Keep language switching on the same section/anchor. Update the page language, document title, meta description, visible labels, placeholders, errors, notices and accessible names together.
7. `heroTitle` contains a line break. Preserve it with CSS or safe text nodes rather than HTML injection.

## Project and learning records

The project has stable ID `personal-portfolio`, category `web`, additional categories `web`, `design`, `engineering`, translated `title`, `summary`, `description`, and shared technology tags. `href` and `sourceUrl` are null until a real, safe public URL is available. Its initial status is `inProgress`; change it only after the relevant work is complete. The year 2026 is the actual session year, not an invented earlier project date.

Learning IDs are `requirements`, `interface` and `quality`. Their descriptions identify work undertaken for this assignment. They must not be presented as completed university courses or certificates.

The final implementation may use a subset of labels; unused copy is harmless but is not evidence that a feature exists. In particular, privacy reset, draft copying, theme switching and form-clearing labels must only be shown if those controls are implemented.

## Contact helper contract

The helper prepares a local draft; it is not a mail service. Use name up to 80 characters, a valid reply email, and a trimmed message of 10–2000 characters. Do not store form data in localStorage, cookies, URLs or a server. Encode subject/body for a `mailto:` URI only after validation. Use an explicit user action to open a mail application; do not claim delivery. If no owner email is supplied, copying a draft may work, but addressed-email controls stay unavailable.

Translate all custom validation errors. Native browser errors depend on browser language, so use the supplied strings in accessible error elements. Provide a polite status area for language/copy/draft outcomes and associate errors with inputs using accessible attributes. Do not clear a visitor's form text when changing languages.

## Privacy wording and implementation check

The privacy text says this website's own code stores only selected language and theme, runs no analytics and does not submit form data to a server. This is a contract to verify in the final code, not a claim that the hosting provider collects nothing. Hosting access logs and security cookies are separately acknowledged. Do not advertise the whole deployment as cookie-free or fully anonymous.

## Review status

The three dictionaries are AI-assisted drafts with matching key sets and now use owner-supplied facts. The student has not yet personally reviewed the generated translations, and no separate human Kazakh-language review is recorded. Browser-test results are tracked separately. Those steps must be recorded separately. Language coverage in a dictionary alone does not establish that every rendered interface state is translated.
