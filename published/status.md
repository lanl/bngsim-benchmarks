# Status

These are the results for bngsim 0.21.0, published 2026-12-25. bngsim 0.22.0 is on PyPI (checked 2026-12-31); its results will replace these when they are published. 13 suites are out of date: something they depend on has changed since they were run, such as a newer version of a simulator; the table says what for each.

The newest bngsim release on PyPI is 0.22.0 (checked on 2026-12-31). We skipped 0.17.3 on purpose ([skipped-releases.json](skipped-releases.json)), so no results are out of date because of it.

| suite | models | tests | bngsim, published | BNGsim's result | status |
|---|--:|---|---|---|---|
| [fit-net](fit-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [ode-net](ode-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [ode-sbml](ode-sbml/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [ssa-sbml](ssa-sbml/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [ss-net](ss-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 20 (10 amici-direct, 10 integration) | 0.21.0, 2026-12-25 | 20 of 20 correct, 0 wrong | out of date |
| [ss-sbml](ss-sbml/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 20 (10 amici-direct, 10 integration) | 0.21.0, 2026-12-25 | 20 of 20 correct, 0 wrong | out of date |
| [ssa-net](ssa-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [psa-net](psa-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [sens-net](sens-net/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 15 (10 auto, 5 fitted) | 0.21.0, 2026-12-25 | 15 of 15 correct, 0 wrong | out of date |
| [ode-antimony](ode-antimony/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 20 (10 self-consistency, 10 with references) | 0.21.0, 2026-12-25 | 20 of 20 correct, 0 wrong | out of date |
| [sens-sbml](sens-sbml/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 10 | 0.21.0, 2026-12-25 | 10 of 10 correct, 0 wrong | out of date |
| [nf-xml-aggregation](nf-xml-aggregation/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 20 (10 nf_exact, 10 nf_reject) | 0.21.0, 2026-12-25 | 20 of 20 correct, 0 wrong | out of date |
| [nf-xml-signaling](nf-xml-signaling/bngsim-0.21.0-9396728b2e36/README.md) | 10 | 20 (10 nf_exact, 10 nf_reject) | 0.21.0, 2026-12-25 | 20 of 20 correct, 0 wrong | out of date |

<details>
<summary>Why the results of 13 suites are out of date</summary>

- fit-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); PyBNF interpreter changed: all 10 members; BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- ode-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); jobs changed (engines or settings): new jobs for all 10 members; jobs no longer defined for all 10 members.
- ode-sbml (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); jobs changed (engines or settings): new jobs for all 10 members; jobs no longer defined for all 10 members.
- ssa-sbml (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); jobs changed (engines or settings): new jobs for all 10 members; jobs no longer defined for all 10 members.
- ss-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- ss-sbml (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- ssa-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); jobs changed (engines or settings): new jobs for all 10 members; jobs no longer defined for all 10 members.
- psa-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- sens-net (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- ode-antimony (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- sens-sbml (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- nf-xml-aggregation (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).
- nf-xml-signaling (bngsim 0.21.0): bngsim 0.22.0 is on PyPI (snapshot: 0.21.0); the environment pins bngsim 0.22.0 (snapshot: 0.21.0); BioNetGen is now 2.9.7 (snapshot: 2.9.6); vendored verdict code is now v0.22.0 (264b78b85774) (snapshot: v0.21.0 (9396728b2e36)).

</details>

A suite's results are out of date when a newer bngsim release is on PyPI or when the repository would now test something different: the suite's models, a model file, a protocol, the way an answer is judged, our test code (problems/ and the code) or the version of a simulator. Regenerating this page (`bench publish --index`) does not rerun any test. `bench staleness` reports why results are out of date; a weekly workflow runs it and keeps an issue open while any suite is out of date. New results for a suite replace the old ones, so this directory holds the results of one bngsim release, and git history holds the rest.

BNGsim's result counts a test as correct if BNGsim agreed with every reference simulator that ran. A failure of a reference simulator (a crash, a timeout or an answer contradicted by two other simulators) does not count against BNGsim, and neither does a disagreement that a review traced to the reference simulator. A test counts as wrong if a disagreement stands or if BNGsim failed or ran out of time, and as declined if BNGsim declined the model or protocol and said why. The outcome of each test is recorded as one of the following codes in the suite's correctness.csv.

- PASS: BNGsim agreed with every reference simulator. Counted as correct.
- REFERENCE_FAILED: BNGsim agreed with every reference simulator that gave an answer. Another crashed, timed out or was contradicted by two other simulators. Counted as correct.
- DIFF: BNGsim disagreed with a reference simulator that no other simulator contradicts. Counted as wrong, unless a review traced every such disagreement to the reference simulator (published/attributions.yaml); then counted as correct.
- UNSUPPORTED: BNGsim declined the model or protocol and said why. Counted as declined.
- EXCEPTION: BNGsim failed on a model that a reference simulator ran. Counted as wrong.
- TIMEOUT: BNGsim did not finish in the time allowed -- its run, or a build its run needs. Counted as wrong.
- BAD_TEST: The model could not be prepared, or every simulator failed. Not judged.
- NOT_APPLICABLE: No reference simulator can run the model (for example, BNG3 on an SBML model with no faithful BNGL form), so there is nothing to compare. Not judged.
- PENDING: The test had no result yet when the suite's results were published, and the results are marked partial. Counted only as pending.
