# Three-language personal portfolio

Software Engineering TSIS #01. An original static portfolio using semantic HTML, CSS and vanilla JavaScript, with Russian, Kazakh and English content.

## Status

**Published on 6 December 2026:** [https://yezhekhan-margulan.infinityfree.me/](https://yezhekhan-margulan.infinityfree.me/).

The portfolio is live on the required free InfinityFree subdomain. The coordinating assistant uploaded and extracted the public-site ZIP into the domain's `htdocs` directory through the hosting File Manager. The public HTTPS page opened without a certificate warning. Owner-supplied biography and the approved contact address are present in Russian, Kazakh and English.

The final hosted record contains **10 passing checks, H01-H10**, in Cloud Chromium: public identity/HTTPS, three-language UI and metadata, project filtering and details, navigation targets and Contact activation, local draft validation/literal text/clipboard, theme persistence, nested custom-404 recovery, working local assets, the published three-language layout at a 360px CSS viewport and mobile-menu focus behavior. The final record is dated 6 December 2026 at 18:54:26 Asia/Qyzylorda (`2026-12-06T13:54:26.057Z`). See `docs/testing/hosted-results.json` and `docs/deployment.md` for observations and their limits. This deployment does not establish owner translation/reflection review, a second browser engine, another person's usability test or teacher approval.

The hosted narrow-layout check used a same-origin iframe at **360 × 900 CSS pixels**. All three language views reported `scrollWidth = clientWidth = 345` with a 360px viewport, so no horizontal page overflow was measured. Recorded language/theme/menu controls measured 44 × 44 pixels. Selecting Contact closed the mobile menu and focused `contact-title`. These are live hosted CSS-layout checks, not physical-phone tests.

## Remaining checks

- [ ] Have the owner review the Russian, Kazakh and English wording, public claims and reflection.
- [ ] Run and record the usability tasks with at least one independent person.
- [ ] Exercise the principal flow in a second browser engine; physical-device behavior is also not yet established.
- [ ] Record real teacher supervision feedback for CP-01 through CP-05 when available.

Historical requirements and AI exchanges retain the state when they were written. Current launch observations are recorded separately; do not convert an earlier pending entry into an invented earlier success.

## Run locally
No package installation or compilation is required for the website.

```sh
node tools/serve.mjs
```

Open the local URL printed by the command. Alternatively, run `python3 -m http.server 8000 --directory site` and open `http://localhost:8000`. JavaScript preferences work more predictably over HTTP than with a `file:` URL.

## Files
- `site/index.html`: semantic page and a readable no-script fallback.
- `site/assets/styles.css`: responsive typography, layouts and themes.
- `site/assets/content.js`: complete UI dictionaries and the public profile/content data.
- `site/assets/app.js`: rendering, language/theme preferences, navigation, project filter and local email-draft helper.
- `site/responsive-preview.html`: unlinked, `noindex` same-origin test page that frames the real home page at a 360 CSS-pixel width; included in the source/upload archive as a QA aid, not a physical-phone emulator.
- `docs/requirements.md`: baseline requirements, user stories, backlog and test plan.
- `docs/design/`: architecture, sitemap, editable UML and desktop/mobile wireframes.
- `docs/evidence/`: actual current-session AI exchanges and provenance.
- `docs/testing/`: observed checks, defects, traceability and outstanding tests.

## Personalize
Edit the profile in `site/assets/content.js` using the schema in `docs/content/`. Only use information you are willing to publish. Null/empty data must be completed or expressly resolved by the owner before claiming the assignment is complete. Do not add private identifiers, phone numbers, grades, home address or unapproved photos.

## Deploy

For updates, upload only the contents of `site/` directly into the existing domain's `htdocs` folder on InfinityFree, preserving `assets/` and `.htaccess`. Do not upload the enclosing repository, reports, AI evidence or credentials. Retest [the public HTTPS website](https://yezhekhan-margulan.infinityfree.me/) after replacing files. See `docs/deployment.md` for the launch record and upload procedure.

## Technical limits

The website has no backend, authentication, database or analytics. Its contact helper validates and prepares a draft locally; actual email sending depends on the visitor's email application and was not performed by the hosted test. Only language/theme preferences are persisted by the application. Hosting access logs, security mechanisms and availability belong to the provider. The HTTPS entry point is verified; automatic redirection from HTTP has not been established by the recorded checks.

A cross-origin iframe in the local QA harness displayed the hosting message “Cookies are not enabled.” The coordinating assistant therefore used the published, unlinked same-origin `responsive-preview.html` fixture for the 360px hosted check; H09 and H10 passed. Its iframe loads `/index.html?lang=ru`; the public root page is unchanged. The fixture measures a CSS viewport and does not establish physical-phone or second-engine behavior. Browser cookie/security settings were not changed for this replacement test.

## Evidence
Git history, preserved initial output, exact assistant-orchestrated AI exchanges, review decisions and test evidence accompany the source. Human/teacher review and hosting checks must not be inferred from automated or AI review.

Source repository: [MargulanYe/tsis01-portfolio](https://github.com/MargulanYe/tsis01-portfolio).

This is a browsable source snapshot uploaded through the GitHub website. GitHub upload commits record delivery; they are separate from the original development history. The included `history.bundle` preserves that real history and its tags. In the bundle, the published and browser-tested website is identified by `hosted-release-v1.0` at commit `54b494927a3105a33bf32143d8efb2ed92876935`. The `repository-source-v1` tag identifies the later source-delivery preparation, which changes documentation and evidence snapshots while preserving all published `site/` bytes. The bundle is created before its own addition to the delivery copy, so it does not contain itself or later GitHub upload commits.

To inspect the original development history after downloading or cloning this repository:

```sh
git bundle verify history.bundle
git clone history.bundle portfolio-history
git -C portfolio-history checkout repository-source-v1
git -C portfolio-history log --oneline --decorate --all
```

The release record, consolidated test results and historical package-verification record are included in their original `docs/` paths. The package-verification record proves the earlier local package check, not remote GitHub verification. PDF reports and the demo file are sent separately; source delivery uses the repository URL instead of an archive attachment. See `docs/submission-without-zip.md` for the delivery format and source identity.

## License
Original project code is provided under the MIT license in `LICENSE`. Personal profile text remains the owner's content. System fonts are supplied by the visitor's device; no font files are bundled. No third-party photos, icon packages or runtime libraries are included in the public website.
