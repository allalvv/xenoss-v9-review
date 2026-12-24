# Validation

The notebook is the executable specification. Use a fresh kernel. The input data and model cache remain outside the submission.

## What was measured

The October–December 2025 slice has 245 calls and 57 signups. One reply was observed per buyer history. These outcomes have been inspected before, and there is no buyer key. Predictions describe association. A paired 5,000-resample interval for the change in AUC from the four-flag model runs from −0.073 to +0.097. Fold-level score scales can differ. The evaluation does not estimate incremental signups.

| Raw model | Later AUC | AP | Excluding agents | Unseen wording | Earlier validation |
|---|---:|---:|---:|---:|---:|
| Original four flags | .564 | .262 | .567 | .564 | .502 |
| Flags and objection | .574 | .275 | .587 | .559 | .519 |
| Flags and buyer prefix | .558 | .250 | .558 | .547 | .543 |
| Flags and both | .576 | .273 | .583 | .559 | .537 |

The model choice was fixed before these results. The objection-only variant did slightly better with agents excluded. The initial margin experiment reached .577 AUC and .549 with agents excluded. The improvement on excluded agents has considerable uncertainty. Only 167 recorded replies cleared, with 41 signups. On that selected subset the new score reached .645 AUC and .384 AP. The other 78 went to review.

The 18 authored prompts favor known vocabulary. The selector and focus rule each solved 120 of 126 contrasts. On 35 reused equal-length comparisons the selector matched 18 joint model judgments, including three of twelve within-topic choices. The raw reaction head matched 19. These are synthetic preferences. The threshold for a future evaluation has not been met.

## Invariants and limits

The notebook checks that inserting stock framing, sympathy, repeated content, generic endorsements and copied objections cannot improve the score or priority on the tested eligible calls. Inputs to the tie-breaker stay identical. Missing permissions and unverified promises cannot win. Original wording always reaches the action checks. A full contact refusal, including “No further contact”, blocks the sales question while a polite closing can clear. The tests cover direct and indirect commitments, explicit negatives, swapped order, missing evidence and multiple permissions.

The vocabulary was revised after failures. These are fixed regression cases. Unseen language may evade detection, lose useful context or falsely trigger a hold. The training sample is small relative to 772 slopes, the two views overlap, and Q has no influence where the new score separates candidates. Require fresh, blinded sales judgments with actual permission data before considering training.
