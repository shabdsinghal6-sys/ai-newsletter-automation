# Security review and boundaries

Use a trusted, owner-controlled directory. This prototype handles fictional data only.
It has no credentials, shell-enabled model, network client, external tool calls,
background job or publisher. doctor.py uses two fixed system queries only on macOS.
Its output omits usernames, file paths, serial numbers, environment contents and keys.

The stage gates apply to real deployment. Never point this build at real data.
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
