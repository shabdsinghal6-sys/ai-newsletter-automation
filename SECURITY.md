# Security review and boundaries

Use a trusted, owner-controlled directory. Fixture mode handles fictional data.
Private cached-release mode processes official release snapshots on the local Mac.
Neither mode grants the model shell access or a delivery path. On macOS,
doctor.py uses two fixed system queries.
Its output omits usernames, file paths, serial numbers, environment contents and keys.

The stage gates apply to production data, automated collection and delivery.
A source may contain instructions, bad dates, private links or false statements.
Pattern screening is secondary. Restrict model capabilities, validate output against
an independently curated ledger and escape all reader data. Human review remains
mandatory. Never infer truth from a second model agreeing.

## Release checks and residual risks

The offline registry only accepts exact lowercase HTTPS fixture URLs and reviewed
source roles. The evidence ledger, Python package and parent directory must be
trusted. A compromised ledger can contain false material. Pattern matching cannot
establish truth or stop every form of prompt injection. Model responses are restricted
to predetermined choices. Output is escaped. The simulation has no executable links.
Local files use owner-only modes, exclusive job locking and atomic replacements.
Checksums detect accidental changes. They do not authenticate hostile changes.

The audit script checks common credential patterns and unexpected Python imports
in working text files. It skips runtime, Git metadata and the optional history bundle.
It is a heuristic. Review the exact upload list, diffs and history separately.
There are no external Python packages. A current vulnerability review of the target OS,
Python, bundled SQLite and future dependencies is still required before live use.

Backups tested here are unencrypted, disposable synthetic data in a temporary directory.
Never use this backup path for private information. Before storing real data, approve
encrypted storage, retention, an independent backup destination and restore testing.
On suspected credential exposure, halt affected work, revoke or rotate the credential
at its provider, inspect affected history privately and resume only after remediation.

Before live collection, document permission and terms per source, enforce TLS,
redirect and address restrictions, connection and read timeouts, size limits and
rate limits. Verify licence and redistribution terms for exact model artifacts.
Before real inference require a loopback-only endpoint, no tools, no cloud fallback,
bounded context, sequential inference, unloading and measured memory headroom.
No source rights, commercial eligibility or legal compliance have been established.

## Private cached-release export gate

Qwen3 4B and 8B run sequentially behind an authenticated loopback listener.
No source fetching occurs in the newsletter command. Release URLs must match
the configured GitHub repository and tag. Export requires an independent review
file bound to the staged draft digest. The export revalidates approved claim text,
passages and source identity from the owner-controlled baseline and cached notes.

The review decision conveys editorial judgment. A digest checks for mismatches
and does not authenticate the reviewer. Keep the local job and review files
owner-only. The result is a private preview with publication disabled.

## Collection boundaries

The collector uses only the allowlisted HTTPS GitHub Releases API endpoints.
Requests are bounded by response size, page size, and timeout. Redirects, fetching
article links, running release-note commands, and downloading release assets are
outside the collector. Only whitelisted release fields are saved. Limits and rejections
are enforced before source data is passed to a model or shown in a preview.
Ranking and reviewed export are local. Exact release identity, excerpts and
the intake review digest are checked before the source ledger is created.

On macOS the collector uses Apple's command-line CA bundle at
`/etc/ssl/cert.pem`. The installed macOS 27.2.1 bundle excludes the eMudhra
roots flagged in Apple's notice. The Homebrew Python default bundle on this
Mac still contained those roots when checked. [Apple notice](https://support.apple.com/en-us/149555)

## History and semantic filter

Published records, ranked notes and model suggestions stay local. The bounded
semantic comparison strips release-note citation formatting and uses structured
responses with agreement in both orders before suppressing a suggestion. It is
a coverage filter and cannot certify facts. An independent claim review and final
editorial decision still gate preview export. No draft, test fixture, or local
preview records itself as published.

## Scheduler runtime boundaries

The launchd agent is per-user. The project uses fixed macOS resource queries
and the allowlisted release collector. The scheduler uses the same local
model lock as manual extraction and drafting, and each model server closes at
the end of its stage. It makes no power, privacy or system configuration
changes. A generated plist must use a project location accessible to the
background process under macOS filesystem privacy rules. The worker requires
source review before drafting and leaves editorial review and export explicit.
