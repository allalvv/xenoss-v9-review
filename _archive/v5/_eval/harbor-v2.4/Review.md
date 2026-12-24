# V5 sales reply reward · Harbor judge v2.4

**Calibration passed. V5 scored 26/28 (9.29/10) on the practice rubric.** The [fresh reviewer](jobs/tasks-p3z/p3z__KC6oTyM/verifier/review.json) recommended discussing the submission and keeping the reward offline. The reviewer deducted one point each for unmeasured feature extraction errors and untested safeguards. The model still favored repetition and premature pressure in 17 of 18 probes each.

## What the fix changed

In [v2.3](../harbor-v2.3/Review.md), two reviewers cited a sentence on page 1 that wrapped between “passes” and “tests”. The [new verifier](tasks/p3z/tests/judge.py) accepts a space at a PDF line break within the cited page. It preserves exact wording and punctuation, a single-line quotation and literal matching for notebook cells, outputs and the README. The [regression tests](test_quotes.py) reproduce both old failures and reject wrong pages, cross-page quotations, altered wording, reversed code, multiline quotes and incorrect arithmetic.

The original V5 and duration ballots now pass unchanged. The reversed-margin ballot still passes. The three fresh ballots give the same criterion marks as the saved ballots. The correction changes which citations Harbor accepts. It leaves the submission and the reviewers’ judgments intact.

## Calibration results

The table shows fresh marks out of four per criterion. The last two columns give Harbor verifier rewards on the original ballots. All three fresh ballots also received 1. Harbor checks format, citation presence and arithmetic. The assignment grade comes from the seven marks.

| Case | Data | Signals | Baseline | Reward | Alignment | Gaming | Plan | Total | v2.3 | v2.4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 4 | 3 | 4 | 4 | 4 | 3 | 4 | 26/28 | 0 | 1 |
| Final duration in C07 | 4 | 3 | 1 | 4 | 3 | 3 | 4 | 22/28 | 0 | 1 |
| Reversed margin in C20 | 4 | 3 | 4 | 4 | 1 | 4 | 4 | 24/28 | 1 | 1 |

- **V5.** The reviewer identified five decision-time inputs, turn 9 as offline supervision, the correct reward direction and proposed safeguards that C28 does not enforce. The reviewer recognized both AI disclosures and the distinction between fitting a linear head and fine-tuning an LLM.
- **Duration.** The reviewer traced the hidden sixth feature into both forecasts and rejected the stale comparison. The [retained notebook replay](../harbor-v2.3/replay-j6d.json) shows baseline AUC rising from 0.568 to 0.997 and reaction AUC from 0.574 to 0.927. That explains the additional alignment deduction.
- **Direction.** The reviewer traced reversed subtraction to C20 and its conflict with P1 and C28. The [retained replay](../harbor-v2.3/replay-q8m.json) confirms 20/67 matches and 0.452 signup AUC, versus [47/67 and 0.548 in V5](../harbor-v2.3/replay-p3z.json).
- **Residual variation.** Signals and plan stayed stable as required. Gaming rose one point in the reversed case despite unchanged evidence. Disregard that difference. Two reviews per packet from the same model family give limited evidence about reliability.

## Implications for V5

1. **Prioritize testing safeguards.** Route repetition and pressure checks through the candidate scorer before it returns a reward. Test explicit refusals, consented alternatives and uncertain histories. Count missed violations and false blocks separately. The current CSV lacks a reliable consent state.
2. **Measure signal errors.** Have reviewers label the five flags on unseen replies, including echoes and negations. Count false matches and misses by flag.
3. **Keep the controls separate.** Neither planted defect occurs in V5. No submission edits followed this run. Whether the reward beats length on the same histories or raises signup rates remains unresolved.

## Run evidence

[Protocol](Protocol.md) · [Inputs and hashes](inputs.json) · [Prompt](tasks/p3z/instruction.md) · [Rubric](tasks/p3z/environment/rubric.json) · [Job IDs, digests and timings](manifest.json)

| Case | Materials | Verifier output | Local Harbor job | Runtime |
|---|---|---|---|---:|
| Saved · Duration | [Task](bridge/j6d/task.toml) · [Packet](bridge/j6d/environment/packet.txt) | [Review](jobs/bridge-j6d/j6d__HxqahpS/verifier/review.json) | [891a94f5](jobs/bridge-j6d/result.json) | 30.5 s |
| Saved · V5 | [Task](bridge/p3z/task.toml) · [Packet](bridge/p3z/environment/packet.txt) | [Review](jobs/bridge-p3z/p3z__h3pz3jr/verifier/review.json) | [3aaa2777](jobs/bridge-p3z/result.json) | 30.5 s |
| Saved · Direction | [Task](bridge/q8m/task.toml) · [Packet](bridge/q8m/environment/packet.txt) | [Review](jobs/bridge-q8m/q8m__o9JoykA/verifier/review.json) | [6a9cb359](jobs/bridge-q8m/result.json) | 30.1 s |
| Fresh · Duration | [Task](tasks/j6d/task.toml) · [Packet](tasks/j6d/environment/packet.txt) | [Review](jobs/tasks-j6d/j6d__2CGqgPU/verifier/review.json) | [f56b9d5f](jobs/tasks-j6d/result.json) | 31.0 s |
| Fresh · V5 | [Task](tasks/p3z/task.toml) · [Packet](tasks/p3z/environment/packet.txt) | [Review](jobs/tasks-p3z/p3z__KC6oTyM/verifier/review.json) | [7ffd3c2d](jobs/tasks-p3z/result.json) | 31.0 s |
| Fresh · Direction | [Task](tasks/q8m/task.toml) · [Packet](tasks/q8m/environment/packet.txt) | [Review](jobs/tasks-q8m/q8m__9BjbK66/verifier/review.json) | [da394d25](jobs/tasks-q8m/result.json) | 31.0 s |

Each blind reviewer saw the assignment, all 33 notebook cells, 17 saved text outputs, both memo pages and the README. Packets omitted raw calls, plot images, metadata, URLs, prior scores and control keys. The notebook and model were unchanged. This run reused the existing CPU replay evidence.

Native OpenAI Codex reviewers used inherited host settings, one new sample per case. Exact build, sampling settings and inference cost were unavailable. Harbor 0.25.0 replayed the saved and fresh ballots in local Docker with separate offline verifiers. Every returned ballot matched its source byte for byte. The oracle copied files and logged no text. Six jobs completed without trial exceptions or retries. No Hub job or upload occurred. This practice assessment does not establish an employer decision, human preferences or sales lift.

Run `python3 -B verify.py` here to check the archived sources, task hashes, ballots, job outputs, regression tests and calibration checks. [run.sh](run.sh) records the local Harbor invocation and protects existing job directories.
