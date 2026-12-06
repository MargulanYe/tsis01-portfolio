# Engineering report narrative

## Purpose and evidence model

This project prepares an original, three-language personal portfolio for Software Engineering TSIS #01. The application is a static website with Russian, Kazakh and English interfaces, a responsive page structure, a learning portfolio, project evidence, privacy information and a local message-drafting interaction. The required production destination is an InfinityFree free subdomain served through HTTPS. Only files under `site/` belong in the public hosting directory.

The engineering evidence has four layers: the initial requirements and design baseline; dated amendments and implementation history; observed tests and verified review decisions; and the release record. These layers answer different questions. A requirement defines intended behaviour. A source file shows an implementation. An executed check shows only the behaviour actually exercised in a stated environment. A public launch additionally requires a real URL and hosted checks. None of these records substitutes for the others.

This report is generated from the current repository documents and structured test/release records. Baseline tables are preserved as planning evidence. Their original NOT RUN or PENDING labels describe the state when the plan was written; the separate current-results chapter reports subsequent observations. An absent test or release record is treated as missing evidence, not as a successful outcome. The generation timestamp identifies the report snapshot, not the launch date.

## Engineering process

The first iteration establishes scope, privacy boundaries, stable requirement identifiers, user stories, layout, multilingual content and a usable prototype. The second iteration uses testing and agent review to correct defects and prepare the submission. The actual iteration record must identify the commits and changes that occurred. Teacher supervision is recorded separately because an AI review cannot establish that a teacher approved the design or release.

The initial requirements excluded all forms. The dated requirements addendum changes this decision: a small local draft helper accepts temporary input, validates it, previews literal text and supports copying. An addressed email action is available only when the owner has approved a public recipient. The site does not send messages or persist the entered personal data. This change creates meaningful validation and error-handling tests without introducing a backend or false delivery claims.

The implementation uses semantic HTML, CSS and browser JavaScript with local content dictionaries. This architecture is portable to the required hosting environment and limits runtime dependencies. Kazakh uses the language tag `kk`, with matching Russian and English variants. The content contract includes navigation, visible copy, accessible names, error messages and page metadata, rather than only translating headings.

## Content, originality and responsibility

The owner has supplied the three name spellings, KBTU Information Systems affiliation and third year, graduation from Lyceum No. 178 in Almaty, an interest in billiards, volunteering experience, bachelor-to-master study plans, and a public email address. The exact answer is preserved in `docs/content/owner-supplied-facts.json`. These facts now support the personalized portfolio and contact configuration. No volunteering organization, dates, awards or completed university subjects were invented. The current project provides a truthful learning portfolio instead of an unsupported course history. Approval of supplied facts is distinct from the still-required review of generated translations and reflection.

The design uses original typography-led composition, local geometric graphics and system fonts. No third-party portrait, certificate, stock photograph or copied biography is part of the planned release. The source license covers the project's original code; it does not transfer ownership of personal content or any later third-party asset. The content inventory records the source, owner, language coverage and publication status of each content category.

AI assistance is disclosed in a separate evidence document. The recorded exchanges are prompts sent by the coordinating assistant to collaborating agents and their complete final responses in this session. They are not presented as student-authored historical prompts. They do not include hidden reasoning, internal tool traces or unrecorded communication. The student remains responsible for understanding the code, reviewing the content and translations, resolving outstanding facts, and explaining the final decisions.

## Reading the outcome

Use the release snapshot, current test table, acceptance-criterion traceability and outstanding-actions list to assess readiness. A passing local check can coexist with a blocked publication criterion. A successful automated check does not establish that another person tested the site, that all generated translations were personally reviewed, or that an assessor approved a checkpoint. Those activities require their own dated records. The final submission must state these limits plainly.
