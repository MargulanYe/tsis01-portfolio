# Project instructions

## Purpose
Build an original three-language personal portfolio for Software Engineering TSIS #01. The required production host is InfinityFree on a free subdomain. Do not substitute another production host or buy services.

## Repository map
- `site/`: the only public deployable files.
- `site/assets/content.js`: translated interface strings and owner-supplied content.
- `docs/`: requirements, design, privacy, iterations, tests, review and AI evidence.
- `tools/`: local development and document-generation helpers; never upload these to hosting.

## Conventions
- Plain semantic HTML, organized CSS and vanilla JavaScript. No runtime dependencies, remote fonts, analytics or remote API calls.
- Use `ru`, `kk` and `en`; translate metadata, form messages and accessible labels as well as visible content.
- Insert user and profile text with `textContent`; allow only reviewed HTTPS and mailto destinations.
- Use guarded storage for language/theme only. Never persist message content or personal form input.
- No fabricated biography, project statistics, approvals, human tests, AI exchanges, deployments or test results.
- Keep unknown owner facts explicit and record them as release blockers. Never present account metadata as a confirmed biography.
- Preserve the initial usable output and real Git history. Do not rewrite earlier evidence to imply a sequence that did not happen.
- Contact drafting is local only; do not claim that a message was sent.
- Respect reduced motion, visible keyboard focus, sufficient contrast and responsive layouts.

## Commands and acceptance
- Preview: `node tools/serve.mjs` then open the displayed local address. The port may be supplied with `PORT`.
- Check JavaScript: `node --check site/assets/app.js` and `node --check site/assets/content.js`.
- Static verification: `python3 tools/check_static.py` when present.
- Report build: `python3 tools/build_documents.py` when present (requires ReportLab and Pillow).
- Read `docs/requirements.md` and any dated addenda before edits. Every AC requires an observed test result or an honest blocked/not-run status.
- Public launch, owner translation approval, teacher checkpoints and another person's usability test require actual evidence.

## Security and submission
No credentials, `.env`, private personal details, Git internals or engineering reports belong under `site/`. The public directory must remain deployable without a build server. Never email the submission unless the owner explicitly authorizes sending.
