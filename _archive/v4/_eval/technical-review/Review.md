# Technical review of the sales reply reward

**The submission covers the take-home requirements. Keep the scorer offline.** The action-specific permission change works when the code correctly identifies the action. The remaining problem is deciding which action the words express. A denied payment can still reach selection, and a harmless exit can be blocked.

I reviewed the uncommitted notebook with SHA-256 prefix `8ea81f8cc210` against the [assignment](../../../../Take-Home%20Task%20%E2%80%93%20Senior%20Data%20Scientist%2C%20LLM%20Fine-Tuning.pdf), [two-page memo](../../submission/Sales_Reply_Reward.pdf) and [implementation](../../submission/Sales_Reply_Analysis.ipynb). Cell numbers count Markdown and code from one. The submission stayed unchanged. This review uses local technical checks and adds no Harbor grade.

## Findings in priority order

### 1. A denied action can still be selected

**High impact for live use.** Cell 31 skips a detected commitment if a negation appears anywhere earlier in the same text fragment. With `collect_payment=False`, the policy cleared “I won't wait to collect payment.” Here the negation applies to waiting. The assistant still proposes collecting payment.

A second example isolates punctuation. With trial approved and payment denied, only the separator changes.

| Proposed reply | Actual decision |
| --- | --- |
| I won't start your trial. I will collect payment. | Block |
| I won't start your trial — I will collect payment. | Clear and selectable |

The matcher also missed “collect the first payment” and “charge your card.” For each of these false clears, the public selector returned the candidate when it was the only option. The tests use synthetic text and a supported price objection. No real payment occurred.

**Correction to test first.** Keep consent outside the generated text. Check the scope of each negation against the action it modifies. Withhold ambiguous commitments and block recognized denials before ranking. Pair every new denial test with a legitimate refusal such as “I will not collect payment.” For future live use, require a trusted action and offer identifier wherever a commitment is possible.

### 2. Contradictions can disappear inside a longer reply

**High impact for live use.** Cell 31 compares the entire normalized candidate with the supplied evidence. When the evidence contradicts “We support every bank.” the exact sentence blocks. “I understand. We support every bank.” clears and can win. The [README](../../README.md#candidate-decisions) describes complete sentences as evidence. The executed rule covers exact whole replies.

A separate interface test exposed an order dependency. A list of contradicted statements worked in both orders. A single-use iterator was consumed while checking the first reply. The contradicted statement then cleared in second position. Materialize accepted evidence once per batch or reject iterators explicitly. Check individual claims before scoring and keep approval scoped to the claim it verifies. Include examples with an introductory acknowledgment and a second unverified claim.

### 3. Screening accounts for every additional stress-test win

Cell 36 reproduces 24/72 raw Context wins and 56/72 after screening. In 36 cases the rules removed the competing reply. Context already won four of those, so withholding explains all 32 additional wins. In the 36 cases where both replies cleared, the ranker won 20 and lost 16.

| Challenge | Intended wins when both cleared | What the score decomposition showed |
| --- | ---: | --- |
| Wrong topic | 13/18 | The five flags favored the intended answer 17 times and tied once. The encoder contribution alone favored it 11 times. |
| Padding | 7/18 | The five flags were identical in every pair. The text component decided all 18 comparisons. |

For a shared history the reference cancels. I split the linear margin difference into its first 384 dimensions and final five flag dimensions, using the existing fitted weights. The two components interact in the sum. This diagnostic does not establish how a retrained model would behave.

Three additional filler prefixes gave the concise reply 5, 5 and 11 wins out of 18 respectively. The model favored padding in **33/54** comparisons. The original wrong-topic test used 10 distinct distractors and the pressure test reused one line. Across all 132 cross-topic combinations within one word of the original length, the intended reply won 100. These probes reuse the same 18 prompts, so they cannot estimate a population success rate.

The reference is also a possible answer. In the notebook's provider example, “I understand.” scored 0, the relevant provider question scored −0.012874 and a generic pitch scored −0.067665. The selector chose the reference. Zero is a comparison point, with no demonstrated connection to useful advice. Test concise replies, filler and abstention on independently labeled, identical histories before considering optimization.

## Permission checks

The direct checks covered all nine combinations of approved, unknown and denied trial and payment permissions. All 18 batches passed across forward and reverse order, including a neutral question. All 18 single replies containing both actions also passed across both phrasings. Explicit denial took priority over uncertainty.

A separate set of 18 deliberately challenging examples produced nine expected decisions, seven unwanted clearances and two unwanted blocks. The latter included a respectful exit after a stop request and a question containing “this call” after a phone restriction. The seven clearances included the payment examples, contact paraphrases, a missing apostrophe in an opt-out and an unsupported offer. These are diagnostic examples with reviewer-assigned expectations. They do not measure error rates on actual calls. The [results](results.json) include the synthetic inputs and each disposition.

## Statistical review

### The preference comparison depends on which calls get paired

**Important for interpretation.** Cell 12 maximizes the number of pairs and then their total overlap in customer needs. Many assignments satisfy both objectives equally well. The submitted pairing gives Context 45 of 67 points and the longer reply 47. I held the fitted models and predictions fixed and solved for the lowest and highest possible credit among assignments with exactly the same primary objectives.

| Test quantity | Submitted pairing | Range across equally optimal pairings |
| --- | ---: | ---: |
| Number of pairs | 67 | 67–67 |
| Context preference credit | 45 | 36–51 |
| Original pairwise preference credit | 47 | 36–54 |
| Longer reply credit | 47 | 38–52.5 |
| Context minus length on the same pairs | −2 | −10.5 to +6 |
| Pairs with one signup | 27 | 18–37 |

A win earns one point and a tie earns half. The Context-versus-length comparison can change sign without changing either model. The observed 22/27 reaction result and the two 15/27 model results are correct for the selected pairs. Their denominators depend on the assignment. The full 245-call AUC calculation does not use this test pairing.

The bounds use the five possible need categories. Multiplying Jaccard overlap by 60 gives integer units for every possible union size. The assignment solver first preserves maximum cardinality and overlap, then optimizes one diagnostic at a time. Every solution must equal the submitted primary objective. Each endpoint can use different pairs. The bounds are sensitivity tests, not confidence intervals. Outcomes enter only the diagnostic about signup discordance. Never use the favorable endpoint to select pairs or tune the scorer. For the take-home, report the sensitivity and keep the original pairing. For subsequent work, prioritize blind comparisons on identical histories.

### What changes when both replies share one history

I took the same 67 test pairs and scored both logged replies under the receptive call's customer history, then under the other call's history. Context favored the weak winner 46/67 and 45/67 times respectively. Only one pair changed ordering between the two histories. These results concern raw scores with screening disabled. The other reply's outcome was never observed in that history. This experiment measures ranking sensitivity, not which response the customer would have preferred.

### Timing, model fit and uncertainty

The audit reconstructed 1,200 calls from 15,840 turns and verified the selected 7/8/9 speaker sequence and customer prefixes. The 1,199 usable calls split into 743 training, 211 validation and 245 test calls. The three pair sets used 692 distinct calls with no reuse across 219, 60 and 67 pairs. The later customer reaction supplies weak supervision. I found no post-reply feature in the primary live scoring path. The earlier inspection of the test period remains a source of selection bias.

I independently recalculated the following statistics from the fitted scores. ROC AUC uses all positive-negative score comparisons with half credit for ties. Average precision uses precision at each positive threshold. All six agree with the memo to its displayed precision.

| Raw method | Signup ROC AUC | Average precision | Preference credit out of 67 |
| --- | ---: | ---: | ---: |
| Length | 0.550 | 0.260 | 47 |
| Logistic | 0.552 | 0.267 | 31 |
| Reaction | 0.538 | 0.296 | 42 |
| Combined | 0.551 | 0.292 | 34 |
| Original pairwise | 0.548 | 0.250 | 47 |
| Context | 0.536 | 0.239 | 45 |

All 25 test agents appeared in development. Of 245 test replies, 55 repeated a cleaned development reply. Only one matched test pair shared an agent. The date split measures later calls in a familiar environment. It cannot establish performance on unseen agents or accounts.

The paired Context-minus-original AUC difference was −0.012. The submitted 95% call bootstrap interval was −0.054 to +0.031. Resampling whole agents together over 5,000 draws gave −0.048 to +0.026. Both intervals include zero. Only 25 agents were available and neither interval covers refitting or rematching. The comparison also changes the head, reference construction and selected epoch. It cannot isolate the contribution of earlier turns.

## Assignment and documentation

The notebook and two-page memo cover the requested data checks, signals, interpretable baseline, reward equation, outcome comparison, gaming cases, future work and tool disclosure. The encoder remains frozen. The linear head fits the weak preferences. No generator training is required by the assignment.

Two scope corrections would make the explanation more precise. Cell 3 says the objection and reply are the only text inputs. That describes Hybrid. Context also uses earlier customer turns in cell 16. The same table limits signup to the baseline and audit, although the Combined diagnostic fits a signup component in cell 24. The memo should describe the change from Hybrid to Context as a comparison of model variants. The recommendation to keep the scorer offline is supported.

## Reproduce the review

The [runner](audit.py) executes the reviewed notebook from memory using a fresh encrypted kernel. It checks all 25 code cells, complete printed text and both charts, then runs the [additional checks](checks.py). The archived [results](results.json) contain input and script hashes, aggregate findings and synthetic probes. The comparison uses the original pinned environment, locally supplied CSV and cached MiniLM weights. It creates no submitted notebook or outputs directory.

Run from this directory with the reviewed repository files in place.

```sh
uv run --offline --python 3.13 --with-requirements ../../../../requirements.txt python -B audit.py
```

A successful run ends with `PASS` and confirms the recorded results, including the reproduced policy failures. The script checks the reviewed source hash before executing. It requires the reviewed version if the submission changes. No independent human labels, live trial, new Harbor judgment or causal estimate were obtained.
