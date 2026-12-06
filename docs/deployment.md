# InfinityFree deployment and launch record

**Launched on 6 December 2026:** [https://yezhekhan-margulan.infinityfree.me/](https://yezhekhan-margulan.infinityfree.me/).

The release was published on a free InfinityFree hosting account and subdomain. The coordinating assistant uploaded the public-site ZIP through the authenticated hosting File Manager, then extracted it into the domain's `htdocs` directory. The real HTTPS page opened without a certificate warning. This update records the observed public launch, while keeping independent human review, owner translation/reflection review, another browser engine and teacher checkpoints separate.

The evidence for this update is the final `docs/testing/hosted-results.json`, copied from the coordinating assistant's live-browser observations in `/workspace/shared/hosted-results.json`. **All 10 hosted checks, H01-H10, are PASS.** The environment was Cloud Chromium with a 1363 × 936 desktop viewport and a same-origin iframe viewport of 360 × 900 CSS pixels. The final record was captured on 6 December 2026 at 18:54:26 Asia/Qyzylorda (`2026-12-06T13:54:26.057Z`). That timestamp identifies the check record, not an invented exact launch time. The hosted narrow-layout check used the published site and does not establish physical-phone, mobile-OS or second-engine behavior.

## Free hosting procedure

1. Open the official client area at https://dash.infinityfree.com/ and sign in or create your own account. Keep account credentials out of chat, source files, reports and the public website.
2. Create a free hosting account and choose an available free InfinityFree subdomain. The exact extension depends on the provider's current choices. No paid domain, plan or subscription is required for this project.
3. Open the File Manager for that account. Locate the document root for that exact subdomain, normally `htdocs`. Back up any existing website before replacing files. This project should preferably use a fresh subdomain so no unrelated website is overwritten.
4. Upload the **contents** of the release's `site/` directory directly into `htdocs`. The deployed index must be `htdocs/index.html`, not `htdocs/site/index.html` or `htdocs/02_Source/site/index.html`. Preserve the `assets` subdirectory and lowercase filenames.
5. Use the actual `https://` URL. The current InfinityFree SSL documentation states that free subdomains use a system-wide certificate and do not require a separate custom certificate order. If the browser presents a certificate warning, do not treat the launch as successful; resolve it with the provider before submission.
6. Check RU, KZ and EN; document language and title; every navigation anchor; mobile navigation and overflow; both themes; loaded styles/scripts/icons; the draft form's validation; and the public contact destination. Exercise the site in a fresh browser session as well as the existing session.
7. Record public URL, exact final source commit, known launch date/time with timezone, host limitations, actual test results and desktop/mobile screenshots. Update `04_Demo.txt` and the report from this evidence. Keep the check timestamp distinct from the launch time when only the launch date is known. Do not replace pending fields with guessed values.

## Upload boundary

Only `site/` belongs in the InfinityFree document root. Never upload the source history bundle, `.git`, `docs/`, reports, AI evidence, account information, personal input notes or local tools to that document root. The source repository and separate report/demo attachments are assessment materials, not website assets. The public site needs no PHP, MySQL, Node.js server, package installation or build step.

All deployed scripts/styles must remain local. The email-draft helper does not submit to a server. A `mailto:` action requires the visitor's configured email application and a real owner-approved public address; opening that application does not prove email delivery.

The source/upload archive also includes `site/responsive-preview.html`, a deliberately unlinked QA page with `noindex, nofollow`. It was published and used for H09/H10. It frames the real `/index.html?lang=ru` on the same hosting origin at a width of 360 CSS pixels. It does not change the public root page, imitate a physical phone or establish a second browser engine. The final hosted record contains the actual layout and navigation observations.

## Host limits relevant to this release

The provider references below document a 1 MB limit per HTML/PHP/JS file, 10 kB for `.htaccess`, and 10 MB for other files. The project's own stricter initial first-party payload target is 250 KB. Verify the actual release size rather than assuming it. Free-hosting access controls, routine request logging or security cookies are controlled by the host and are outside this application code. No backend availability or email-delivery guarantee is made.

The application has no server-side message endpoint, database, authentication or analytics. The draft helper uses temporary browser memory, and its copy action was observed to match the test text; the hosted test did not send an email. The visitor still needs a configured mail application to use the `mailto:` action. Only language and theme preferences are stored by the application. The verified HTTPS entry point does not prove an automatic HTTP-to-HTTPS redirect. The custom error page and its return link were observed, but the hosted record does not independently capture the missing path's HTTP response status.

During hosted responsive-test preparation, a cross-origin iframe from the local QA harness displayed the provider message “Cookies are not enabled.” The observation is an embedding/cookie-context limitation of that fixture, not evidence that the portfolio itself failed its 360px layout. The same-origin preview page above replaced that fixture and passed H09/H10 without changing browser cookie/security settings. The observed message must not be relabeled as an unobserved bot-block response.

## Launch evidence table

| Item | Current evidence |
| --- | --- |
| Hosting account/subdomain | Free InfinityFree hosting is active for the `yezhekhan-margulan.infinityfree.me` subdomain |
| Public HTTPS URL | https://yezhekhan-margulan.infinityfree.me/ |
| Upload | Public-site ZIP uploaded and extracted into `htdocs` through the File Manager; see `docs/testing/screenshots/hosting-files.jpg` |
| HTTPS certificate | Public HTTPS page opened without a certificate warning; H01 |
| HTTP redirect | Not established by the recorded hosted checks |
| Hosted RU/KK/EN and metadata | All three languages, titles and document-language values observed; H02 |
| Project interaction | Engineering filter showed the real project; details disclosure expanded; H03 |
| Navigation | All six navigation targets existed and Contact activation reached `#contact`; H04 |
| Local contact draft | Required-field errors, literal markup, correct approved recipient and matching clipboard text observed; no email sent; H05 |
| Theme persistence | Dark theme remained after a real hosted-page reload; H06 |
| Custom missing-path recovery | `/qa/missing-page` displayed the trilingual error page and the English return link opened the home page in English; H07 |
| Assets and error diagnostic | Styles and both local scripts worked; the sampled origin-filtered diagnostic contained no portfolio-origin errors; H08 |
| Hosted narrow layout | H09 PASS: RU/KK/EN in a published same-origin 360 × 900 CSS-pixel iframe; each view measured `scrollWidth = clientWidth = 345`, with viewport width 360; recorded controls were 44 × 44 pixels |
| Hosted mobile menu/focus | H10 PASS: menu opened, Contact navigation closed it, hash became `#contact`, and focus moved to `contact-title`; content and scroll widths remained 345px |
| Launch date | 6 December 2026; exact launch time was not separately recorded |
| Hosted evidence timestamp | `2026-12-06T13:54:26.057Z`, or 6 December 2026 at 18:54:26 Asia/Qyzylorda |
| Public contact | Owner supplied and approved ezhekhanmargulan@gmail.com for the portfolio |

Screenshots of the live desktop page, narrow layout and error recovery are `docs/testing/screenshots/hosted-desktop.jpg`, `docs/testing/screenshots/hosted-mobile.jpg` and `docs/testing/screenshots/hosted-404.jpg`. The mobile image is the unchanged browser JPEG of the measured iframe region. These images supplement the observed interaction record; a screenshot alone does not prove all functional behavior.

## Remaining release and review checklist

- [ ] Obtain owner review of all three generated language variants and the reflection. Supplying biography facts did not complete this review.
- [ ] Execute the usability sheet with at least one independent person and record actual feedback and corrections.
- [ ] Test the main flow in a second browser engine. This hosted record uses Chromium only; it does not establish real mobile hardware behavior.
- [ ] Record actual teacher feedback/approval for CP-01 through CP-05 when it is received.

The website is publicly launched. The remaining review and evidence steps are still required before describing the entire assignment as fully completed. Keep historical baseline and AI-exchange records unchanged; add later outcomes in current release/test records.

## Verified provider references

- InfinityFree, “Why do I see the default welcome page,” especially document-root and index-file instructions: https://forum.infinityfree.com/t/why-do-i-see-the-default-welcome-page/49317/1 (checked 2026-12-06).
- InfinityFree, “How to get Free SSL (HTTPS) on InfinityFree,” free-subdomain note: https://forum.infinityfree.com/t/how-to-get-free-ssl-https-on-infinityfree/49323/ (checked 2026-12-06).
- InfinityFree, “Why are my files deleted after uploading them?”, file locations and size limits: https://forum.infinityfree.com/t/why-are-my-files-deleted-after-uploading-them/49310 (checked 2026-12-06).

The launch statements above come from the actual authenticated upload and live-browser checks. No paid hosting or domain purchase is recorded.
