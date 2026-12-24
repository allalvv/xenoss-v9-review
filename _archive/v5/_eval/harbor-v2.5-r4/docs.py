from pathlib import Path
src=Path(__file__).parent/'before'
def update(name,edits):
    s=(src/name).read_text()
    for a,b in edits:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    (src.parents[2]/name).write_text(s)
old=next(line for line in (src/'README.md').read_text().splitlines() if line.startswith('Only a trusted caller'))
update('README.md',[
('The fixed turn positions are specific to this script.', 'Section 2 checks the five input names and rebuilds all 1,199 rows after setting final duration to zero. Every input stayed identical. The fixed turn positions are specific to this script.'),
(old,'''A trusted caller supplies permissions by action and the exact replies authorized for this customer. The CSV contains neither. The following example permits a trial and explicitly denies payment.

```python
trial = "I will start your trial."
payment = "I will collect your payment."
both = "I will start your trial and collect payment."
history = ["It sounds expensive to be honest."]
decisions = compare(
    history, [trial, payment, both, "I will start your trial next month."],
    consent={"start_trial": True, "collect_payment": False},
    authorized=[trial],
)
assert [d.status for d in decisions] == ["clear", "block", "block", "review"]
```

A denial overrides any other permission in the same reply. If payment permission is missing, the two payment proposals go to review. Changing the trial date also requires fresh approval. Matching ignores case, curly apostrophes and extra whitespace. If nothing clears, `select` returns no suggestion.

The screen respects phone, email and SMS restrictions. A question about “this call” can pass after a request to stop calling. A promise to dial the customer again is blocked. Known contradictions block a reply, and flagged offers need separate verification. The rules can miss unfamiliar wording. They apply at selection time and leave the weak-label training run unchanged.'''),
('### Does earlier context matter?', '''### What if both replies use the same history?

Each historical pair spans two calls. I scored both replies against each customer history in turn. The reaction score earned 42 and 41.5 points out of 67. Logistic regression earned 35 and 35.5. The pairwise reward and length each earned 47 under either history. The reward uses the normalized objection shared by the pair. This check cannot tell us how a particular buyer would have responded to the other reply.

### Does earlier context matter?''')])
update('VALIDATION.md',[
('## Topic sensitivity','''## Input and history checks

**Final duration.** Section 2 checks the five ordered feature names and the matrix dimensions. It rebuilds the inputs from copies of all 1,199 calls with final duration set to zero. Every feature stayed identical. This test protects against accidental use of the finalized duration field. Other leakage risks still need separate checks.

**Shared history.** Section 7 scores both replies against the same customer prefix, then switches to the other prefix. It reuses the fitted models, recalculates topic overlap and keeps the original weak label. Each column covers the same 67 pairs. Ties earn half credit.

| Scorer | Original histories | Both on receptive history | Both on other history |
|---|---:|---:|---:|
| Longer reply | 47 | 47 | 47 |
| Logistic regression | 34.5 | 35 | 35.5 |
| Reaction score | 42 | 42 | 41.5 |
| Pairwise reward | 47 | 47 | 47 |

The pairwise model uses only the normalized objection and the reply. Every pair shares that objection, so its score stays fixed by design. The two replays give no additional independent observations. Neither measures the effect of replacing a reply in a live call.

## Topic sensitivity'''),
('### New boundary checks','''### Consent and conflicting instructions

Section 9 checks all nine combinations of approved, denied and unknown trial and payment permissions. Reversing the candidates preserved decisions and scores within 0.00001. The 18 combined-action cases cover both clause orders. A denial overrides even a match on the trusted wording list. Missing permission triggers review unless another action is denied.

| Trial approved, original wording authorized | Trial only | Payment only | Trial and payment |
|---|---|---|---|
| Payment denied | Clear | Block | Block |
| Payment unknown | Clear | Review | Review |
| Payment approved and all three texts authorized | Clear | Clear | Clear |

For 25 labeled commitments the screen withheld all 425 combinations with permission for only a different action, even when the exact text was listed. With all actions permitted it withheld all 600 combinations where the listed reply differed. These checks cover known phrases. They cannot establish that the screen detects every action.

All 18 additional contrast cases passed. They include payment paraphrases, promises to dial a customer after an opt-out, respectful exits, neutral mentions of the current call and unsupported free offers. The screen also checks contradicted statements after a preamble, with evidence supplied in either candidate order.

### Other boundary checks''')])

