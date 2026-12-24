# Harbor evaluation evidence

The [V9 hiring committee rerun](XENOSS_20261224_Committee_V9_Refresh/Comparison.md) tested the submission from commit `e7c1c4d` against seven alternatives. V9 received three first choices and V5 Context received one. See the [36 ballots](XENOSS_20261224_Committee_V9_Refresh/Ballots.md) and [timing and token counts](XENOSS_20261224_Committee_V9_Refresh/comparison.json). The [first V9 simulation](XENOSS_20261224_Committee_V9/Comparison.md) used earlier V8 and V9 inputs.

See the [V7 comparison](XENOSS_20261224_Harbor_V7/Comparison.md) for all versions and both supplied comparisons. The [V6 revision](XENOSS_20261224_Harbor_V6/revision/Comparison.md), [earlier V6 review](XENOSS_20261224_Harbor_V6/Comparison.md) and [V4/V5 baseline](XENOSS_20261224_Harbor_V4_V5/Comparison.md) preserve the findings that motivated later changes.

| Record | What it establishes |
|---|---|
| [V6 submission](../v6/submission/) | The notebook matches the final V6 consent run. The current PDF includes a later layout and formula explanation. The original snapshots remain in the reports. |
| [V7 blind review](XENOSS_20261224_Harbor_V7/release/ballots/k7s.json) | A reviewer awarded 27/28 before the final account-action change. |
| [Final V7 checks](XENOSS_20261224_Harbor_V7/final/final.json) | The patched screen matched 1,136 of 1,136 expected decisions on the expanded test. The [submission](../v7/submission/) includes that patch. |

Run `python3 _archive/harbor/verify.py` from the repository root to check the saved evidence with the standard library. The check reads reports, hashes, ballots, outcomes and verifier records. It makes no network calls. The 35 review replays include controls. A replay reward of 1 validates the ballot. The 14 behavioral trials instead measured agreement with expected screen decisions.

This export preserves task inputs, review packets, ballots, frozen submissions and execution evidence for the linked comparisons. The folder for the five-way study includes only its telephone probe referenced by the V6 report. Local settings, caches, intermediate builds and unrelated Career records are excluded. Review maps identify the masked variants and input hashes. Keep them separate from reviewer packets.

Machine-specific repository and trial locations were made relative to the repository root and this evidence directory respectively. The source-record checksums reflect those edits. [Original hashes](original-hashes.json) identify files before path normalization and the review-map link adjustment. The original local records are unchanged. Historical generation scripts document the runs and can write files. Use the read-only verification command above to inspect this archive.

## V5 Context dependency update

The [V5 Context requirements](XENOSS_20261224_Harbor_V7/frozen/v5c/requirements.txt) in the V7 study now pin Transformers 5.27.1 to address GHSA-p9cj-vqc4-6qf6. The saved notebook and committee records still describe the original run with 5.22.2. The [original hashes](original-hashes.json) preserve the earlier requirements checksum. The [source record](XENOSS_20261224_Harbor_V7/source.json) and [manifest](XENOSS_20261224_Harbor_V7/manifest.json) cover the updated files.
