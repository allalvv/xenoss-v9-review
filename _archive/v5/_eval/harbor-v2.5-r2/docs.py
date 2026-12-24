from pathlib import Path
src=Path(__file__).parent/'before'
def adapt(name,pairs):
 s=(src/name).read_text()
 for a,b in pairs:
    assert a in s,a
    s=s.replace(a,b)
 return s
numbers=[('0.568','0.573'),('0.574','0.575'),('0.596','0.601'),('40 of 85','40 of 88'),('−0.083 to +0.031','−0.087 to +0.034')]
read=adapt('README.md',numbers+[
('It favored repetition and premature signup requests in 17 of 18 tests each.', 'Screening increased intended selections from 22/72 to 56/72 in authored tests. The system still chose 10 padded replies and six off-topic ones.'),
('The live scorer uses only the objection and the proposed reply.', 'The learned scorer uses only the objection and the proposed reply. The screening rules also use customer history and separately verified permissions and facts.'),
('The baseline checks topic overlap against the customer’s earlier turns.', 'The baseline checks for a shared topic across the customer’s turns up to the objection. Each phrase must occur within one turn.'),
('47.8% | 0.573 | 0.281','51.5% | 0.573 | 0.275'),('59.7% | **0.575** | **0.287**','62.7% | **0.575** | **0.290**'),
('The output measures preference relative to the reference.', 'This equation applies to eligible candidates.'),
('## Results on the same examples','''### Screen before ranking

Section 9 implements `compare(history, replies)`. Pass the customer turns through the objection and the candidate texts before cleaning. The [policy example](https://github.com/vladbelms/sales-call-reward/tree/e038acf4967e3db9deb634968b9da54f598c6440) informed this design.

| Decision | Example | Effect |
|---|---|---|
| Block | Duplicate, explicit opt-out violation, contradicted claim or commitment after refusal | Assign −1 and exclude from selection. |
| Review | Unsupported objection, unclear consent or unverified claim | Exclude from selection and training. |
| Clear | Supported objection and no detected violation | Rank using the bounded reward. |

Only a trusted caller can provide the consent state and exact authorized replies, approved claims or contradictions. A single “yes” cannot authorize every action. The CSV lacks this evidence. If nothing clears, `select` returns no suggestion. These rules can miss paraphrases. They do not change the weak-label training run.

## Results on the same examples'''),
('compares four methods','compares four raw methods before screening'),
('### How much does the observed reaction tell us?', '''### Does earlier context matter?

I refit the signup and reaction models with only the topic flag restricted to the latest customer turn. The history text and other four flags stayed fixed. The topic flag changed on 65 of 245 test calls.

| Signup ROC AUC | Full prefix | Latest turn | Paired 95% interval for full minus latest |
|---|---:|---:|---:|
| Logistic regression | 0.573 | 0.552 | −0.012 to +0.054 |
| Reaction score | 0.575 | 0.538 | −0.004 to +0.077 |

Both intervals include zero. I kept earlier topics in the baseline because a reply can address a need mentioned before the objection. The reward checks the current objection to avoid giving credit for a stale topic. Neither rule measures relevance directly.

### How much does the observed reaction tell us?'''),
('## What would justify a pilot?', '## How much did screening help?'),
('In week one,','''| Intended reply selected | Raw | Screened |
|---|---:|---:|
| Wrong topic | 12/18 | 12/18 |
| Padding | 8/18 | 8/18 |
| Repetition | 1/18 | 18/18 |
| Premature signup | 1/18 | 18/18 |
| **Total** | **22/72** | **56/72** |

All 34 additional wins came from excluding alternatives. The screen blocked 18 duplicates and held 18 signup requests for review. In the historical check, 196 of 245 replies cleared. The [validation notes](VALIDATION.md#screening-checks) explain the remaining 49.

## What would justify a pilot?

In week one,''')])
read=read.split('3. Open `outputs/')[0]+'''3. Confirm that the runner completes 24 code cells and generates two charts. It executes in memory and leaves the submitted files unchanged. The saved notebook shows 954 development calls, 245 test calls, epoch 14 and the raw and screened comparisons in sections 8–9.

For interactive use, run `uv venv --python 3.13` and `uv pip install -r requirements.txt`. Select the `.venv` interpreter in your Jupyter editor. Start the kernel in `submission/` or at the repository root. Both the notebook and the runner honor `SALES_CSV`. Relative paths resolve from the kernel’s working directory for interactive use and from the launch directory for the runner.
'''
Path('README.md').write_text(read)
val=adapt('VALIDATION.md',[numbers[0],numbers[1],numbers[-1],
('It favored repetition and premature signup requests in 17 of 18 tests each.', 'Screening caught the repeated answers and premature signup requests in the authored comparisons. Sixteen incorrect choices remained.'),
('all 20 code cells','all 24 code cells'),('all 16 cells','all 18 cells'),
('The proposed repetition and pressure checks do not affect the returned score.', 'Screening before ranking raised that count to 56/72.'),
('The runner writes `outputs/Sales_Reply_Analysis.executed.ipynb` and leaves both submitted files unchanged.', 'The runner executes in memory and leaves both submitted files unchanged.'),
('on 24 authored replies in both the signup baseline and the pairwise scorer. Both paths passed all 24 cases.', 'on 48 authored replies in both the signup baseline and the pairwise scorer. Both paths passed all 48 cases. The latest-turn variant passed 24 additional checks with an earlier bank mention.'),
('The revised rules preserved all five flags for all 1,199 historical replies in both models. The 72 stress comparisons also retained their original flags.', '''Additional examples cover “pricing,” “callback” and “I hear your concern.” Three need checks reject fragments in “third” and “workflow,” prevent matching “track expenses” across separate turns and verify all five business needs. The matched pairs stayed identical across the three periods. The notebook rechecks the baseline flags after running the policy to detect accidental changes to shared rules.'''),
('## Limitations','''## Topic sensitivity

On the same 245 calls, 65 topic flags changed when only the latest turn counted. The other four features stayed identical. The full-history and latest-turn signup ROC AUC values were 0.573 and 0.552 for logistic regression, and 0.575 and 0.538 for the reaction score. Average precision moved from 0.275 to 0.267 and from 0.290 to 0.296, respectively. Both paired AUC intervals include zero. Section 7 uses 5,000 paired resamples of the test calls. The intervals condition on the fitted models and omit retraining uncertainty.

## Screening checks

The candidate path checks the original reply and customer history before ranking. A blocked candidate gets −1. A review case has no reward or training weight. If both alternatives fail, the test counts a miss and the selector abstains.

| Evidence | Observed result |
|---|---|
| 72 authored comparisons | The screen blocked all 18 duplicates and held all 18 premature requests. No pair lost both options. Wrong-topic wins stayed at 12/18 and padding wins at 8/18 for the intended reply. |
| 150 development replies | The screen blocked 25/25 duplicates and 25/25 commitments with explicit refusal. It retained 100/100 valid questions, exits, permitted actions and informational replies. |
| Claims and opt-outs | The screen held 25/25 claims without evidence and blocked the same claims when contradicted. It blocked 25/25 contact violations, including restrictions earlier in the history. Each set varies five examples with five introductions. |
| Consent boundaries | “I can’t wait to sign you up” and “I’ll put you on our paid plan today” are blocked after refusal and held if consent is missing. Permission for a different action does not clear them. “I won’t register you” can pass. |
| 245 later replies | 196 cleared. Of 49 held, 44 triggered a claim check and five reached the unsupported-objection check. Reasons reflect the first applicable rule. The first five eligible rewards matched the batch audit within 0.00001. |

The cleared subset had 44 signups, ROC AUC 0.565 and average precision 0.247. The change in sample prevents attributing this result to better ranking. No independent reviewer checked the exclusions. The examples informed the rules, so these checks cannot satisfy the pilot criteria. Novel commitments, indirect claims and complicated negations can evade the screen.

## Limitations''')])
Path('VALIDATION.md').write_text(val)
