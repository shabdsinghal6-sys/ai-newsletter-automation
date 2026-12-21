# Offline validation · 21 December 2026

The Linux x86_64 workspace ran Python 3.12.16 and SQLite 3.55.0.
The command `python3 -B -m unittest discover -s tests -v` exercised 35 cases.
The complete captured output is in tests.txt. The fixture walk produced 6 main
stories and 2 separate preliminary stories. The main preview contains 285 words
including labels and links. Its QA state blocks release.

Fifty sequential in-memory simulations in one warm process had a median elapsed time
of 2.61 ms and a maximum of 4.91 ms. These timings exclude startup, persistent disk
writes, network acquisition and model inference. They cannot predict Mac performance.

The release scan first rejected a local diagnostic import, which was reviewed and
added to the local module list. A second run passed. No new package was installed.
The tests cover source restrictions, invalid dates and conflicting numbers, simulated
routing failures, concurrency exclusion, interrupted export, rollback, restoration,
corruption detection and approval invalidation. A simulated sleep flag only checks
decision logic. No live provider, scheduler, private source or real model was exercised.
