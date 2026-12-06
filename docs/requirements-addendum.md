# Requirements addendum - local draft helper

Date: 2026-12-06. Author: coordinating AI assistant. Owner/teacher approval remains pending.

The initial planning agent proposed excluding all forms and marking form testing NOT APPLICABLE. This suggestion is rejected for the final design: a small client-side email-draft helper is useful and permits meaningful input-validation testing without inventing a backend. It does not send messages and does not store entered personal data. Authentication remains out of scope.

The phrase "collect no visitor personal data" in NFR-04 is clarified: the website makes no remote submission and persists no name, email or message; the visitor may enter draft text temporarily in browser memory. Hosting providers may independently keep request logs or use their own security mechanisms. The website must not promise that its host uses no cookies or logs.

## Added requirement and story

**FR-13:** Let a visitor validate a name, reply email and message locally, preview a safe text draft, copy it, and optionally open the visitor's email application addressed only to an owner-approved public address. Never claim delivery. If the owner has not supplied contact details, make the recipient unavailable explicitly and keep any compose action disabled/absent.

**US-11:** As a visitor, I want help preparing a short message while understanding where it goes and whether it has been sent.

- **AC-17:** Given missing, malformed or excessive input, when I request a draft, then localized inline errors identify the field and no successful-send claim is shown. Planned test **T21**.
- **AC-18:** Given valid input, when I prepare a draft, then the preview contains literal safe text, copying has a real success/failure status, and the website makes no network submission or persistent personal-data write. Planned test **T22**.
- **AC-19:** Given no approved recipient, when I prepare a draft, then I see the missing-contact notice and no bogus mailto destination. Given an approved address, opening mail uses that exact address and URL-encoded text. Planned test **T23**.

Tests T14/T21-T23 should test the local form instead of labeling all forms out of scope. A test fixture may use synthetic example.org data for validation only; fixture data must never become public owner content.
