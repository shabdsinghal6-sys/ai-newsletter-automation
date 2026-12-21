# AI newsletter automation

Offline development build 0.1.1 · Python 3.12+ · macOS or Linux with the IANA time zone database

This release runs a fixed fictional Monday morning. It produces a reader preview
and a preliminary Thursday draft. It never contacts a source, starts Ollama, schedules
a process or sends mail. No package installation, account or key is needed.

## Resume the project in local Codex

Start with AGENTS.md and HANDOFF.md. The original governing instructions and full
Phase 1 plan live in OPERATING_INSTRUCTIONS.md and PHASE_1_EXECUTION_PLAN.md.
The current project records and latest private GitHub main replace chat-memory
dependence. Follow the permission boundaries and perform actual target validation.

## First check

Open Terminal in the project directory. The read-only diagnostic checks
available tools, storage, SQLite and India time zone data. On macOS it also reads CPU and memory details.
It does not enumerate models. Review the report before sharing it.

```sh
python3 -I -B -S doctor.py
```

If Python or SQLite is missing, stop and review options before installing anything.

## Run the simulation

For an in-memory run that leaves no demo database, use `python3 -B -m newsletter demo --dry-run`.
To produce local files from the same fixtures, run the following command.

```sh
python3 -B -m newsletter demo
```

Expect six stories, two buffer entries and release_allowed set to false. The
reader files are under runtime/outputs/v0001/preview. Open edition.html locally.
The fictional links are displayed as text to prevent accidental requests.
The internal folder holds evidence, QA and a preliminary draft. Only use a version
with a COMPLETE marker. Run `python3 -B -m newsletter verify` to compare all six
files and the marker against the latest committed demo run. This read-only check
also blocks unexpected files in either output folder. The integrity check cannot
establish the truth of a claim or grant permission to send. Check that the last command succeeded. An older export may
still exist after a failed run. The initial fixture has 285 words including labels and links.

## Maintenance

- Run `python3 -B -m unittest discover -s tests -v` after changes.
- Run `python3 -I -B -S audit.py` before committing. Review the staged diff manually.
- Repeating a run reuses the version for the same payload. A different payload creates
  another version. There is no human approval command in this simulation.
- On a failed run, fix the input, storage or permission problem and rerun. If SQLite
  is corrupt, keep the damaged directory for investigation. Move it aside and replay
  only the supplied fixtures in a fresh folder. Avoid overwriting unique data.
- Only the original offline ZIP includes a local history.bundle. To recover source history in a new
  sibling directory run `git clone history.bundle ../newsletter-recovered` from that
  extracted folder. For current development use the private GitHub main branch. For rollback, inspect
  earlier commits with `git log --oneline` and use a fresh worktree at a reviewed commit.
- Read PROJECT_STATE.md and SECURITY.md before further work. No public deployment.

## Rerun the private edition with llama.cpp

The standalone Qwen3 path accepts a local `llama-server` executable and two local
GGUF files. Use the same verified claim ledger and source snapshots as the previous
trial. The command starts a temporary loopback server for 4B extraction, shuts it
down, then starts and stops a separate server for 8B drafting. Model weights,
binaries, input notes, and drafts belong in the ignored runtime folder.

From the project directory on the configured Mac, choose a new output folder for
each run.

```sh
umask 077
python3 -B -m newsletter.grounded_field_trial \
  runtime/field-edition runtime/field-edition-rerun runtime/field-edition-next \
  runtime/llama-b13368/llama-b13368/llama-server \
  runtime/local-weights/qwen3-4b.gguf runtime/local-weights/qwen3-8b.gguf
```

The run cross-checks the previously reviewed facts and uses 8B to draft the
practical exercises. Review the complete output before any editorial approval.
See the handoff and validation report for the actual Mac results.

## Draft, review and export through the newsletter CLI

Use a fresh job name from the project directory. The draft command uses the
configured Mac's cached release notes, reviewed fact baseline, standalone binary,
and local GGUFs. Run it with `--help` for path overrides.

```sh
python3 -B -m newsletter private-draft mac-private-example
```

In `runtime/private-editions/mac-private-example/`, read `raw-draft.md` against
`draft-ledger.json`, `evidence.json`, and the cached release notes. Copy
`review-template.json` to a separate owner-only file. The reviewer can revise the
exercises and set the status to `reviewed` after independently checking the copy.
Preserve the draft digest. Changes to facts or evidence require a new checked
baseline and draft.

```sh
python3 -B -m newsletter private-export mac-private-example \
  --review runtime/private-editions/mac-private-example/editor-review.json
python3 -B -m newsletter private-verify mac-private-example
```

Open the HTML, text or JSON in the exported version's `preview` folder under
`edition/outputs`. Evidence and QA are in `internal`. The private draft stays
on hold until the review file matches it, and export keeps publication disabled.

To test another approved batch, pass the matching `--cache` and `--baseline`
directories to both `private-draft` and `private-export`. The checked baseline
can include an `exercise_topic` on each story to guide 8B for a different
release. It is checked as part of the staged draft along with the locked claims.

## Collect, rank and review the seven approved release feeds

Run these explicit commands from the project directory. Each collection makes up
to one HTTPS request per approved GitHub repository, keeps only release metadata
and notes, and reuses cached pages on HTTP 304. The seven-day window is measured
from the batch's recorded collection time in UTC.

```sh
python3 -B -m newsletter collect-releases example-batch
python3 -B -m newsletter rank-releases example-batch
python3 -B -m newsletter extract-releases example-intake --batch example-batch
```

Use `--since-batch` with ranking or extraction to skip unchanged notes from an
explicit earlier batch. This comparison does not treat collection as publication.
Use `--max-age-days` on ranking or extraction for an intentional retrospective.
The rank report includes the window, scores, reasons for rejection, and source
URLs. It ranks releases by recency and substantive change signals and keeps at
most one per project. Thin results stay eligible for research. A full private
edition requires at least five independently reviewed source stories.

Review the proposed 4B excerpts and the exact cached notes in
`runtime/release-intakes/example-intake/`. Copy the source review template to an
owner-only `source-review.json`. Fill in each reviewed headline, exercise topic,
and claim with the supporting zero-based passage indices from `intake.json`.
Remove stories you decline, preserve the intake digest, and change the status to
`reviewed` after checking the source material. Then run:

```sh
python3 -B -m newsletter review-sources example-intake \
  --review runtime/release-intakes/example-intake/source-review.json
python3 -B -m newsletter private-draft example-edition \
  --cache runtime/release-intakes/example-intake/cache \
  --baseline runtime/release-intakes/example-intake/baseline
```

The draft verifies the curated passages with 4B and uses 8B for the exercises.
Follow the private export instructions above, passing the same cache and
baseline paths to `private-export`. The separate final editorial review still
binds to that specific draft.

## Avoid repeating coverage

Ranking excludes release URLs in the owner-confirmed local publication history.
During extraction, 4B also compares promising suggested passages with
higher-ranked suggestions and recent publication summaries. It removes a
semantic match only when the model identifies the same specific change in
both comparison orders. Unclear results stay in review. The intake records
suppressed passages and the history revision it used. A history change requires
a fresh intake before review, drafting, or export. Coverage is conservative:
the shared-word shortlist can miss paraphrases, and an exact previously covered
release URL is excluded at release level.

Private drafts and exports never add publication history. After an edition has
actually been published externally, record its verified version and actual
timezone-qualified timestamp with:

```sh
python3 -B -m newsletter record-publication my-edition --version 1 \
  --published-at '2026-12-21T08:00:00+05:30'
```

This only writes local history. Use `--publication-history` to select a separate
history database for validation. Use the same path for ranking, intake, source
review, private drafting and private export when testing with a separate file.
