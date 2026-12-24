# Interview talk track · v5

A short map for the 60-minute walkthrough. Lead with the offline recommendation, then explain the evidence and where the plan would change it.

## Three decisions to narrate

1. **Protect the outcome and keep the baseline simple.** The closing exchange leaks signup: `[EMAIL]` appears in all 232 successful calls and none of the other 968. I exclude the close, final duration and wrap-up label, keep one first reply per call, and use turn 9 only as an offline reaction label. **Notebook section 1–2.** The five-flag logistic baseline reaches signup ROC AUC 0.573 against 0.500 for a constant score.
2. **Use weak preferences instead of pretending to have counterfactuals.** Each customer heard one reply. I pair calls within each period on the normalized objection and a shared need, treat a receptive next turn as a weak win, and train only a linear head on frozen MiniLM features against the fixed reference “I understand.” **Sections 3–7.** Validation selected epoch 14; test AUC is 0.548 versus 0.550 for length and 0.575 for the reaction score. Holdout AUC is 0.510 on unfamiliar wording; validation calibration is Brier 0.176 and log loss 0.534. These comparisons are descriptive, not causal.
3. **Screen before ranking and state the limits.** The raw scorer is easy to game: it chose repetition and premature signup in 17 of 18 cases each. Screening raises intended selections from 22/72 to 56/72 by excluding alternatives, while the ranker wins 20/36 when both replies clear (55.6%, vs 18/36 expected by chance; the 36 comparisons reuse 18 objections, so the independence-based 95% interval 39.6%–70.5% is illustrative). **Sections 8–9.** The screen blocks duplicates, contact violations and refused actions; referrals cover unverified claims, unknown consent and unsupported objections. It cleared 178 of 245 later replies. Generic sympathy still raises 149 of those scores, and phrase rules can miss unfamiliar wording.

## What I would do with two more weeks

- **Week 1:** blinded, outcome-hidden human comparisons on fresh histories, with randomized order, ties and rejection allowed, and a third reviewer for disagreements.
- **Week 2:** retrain only if the fresh comparisons support it; require 100/100 prohibited replies withheld, at least 95/100 valid replies retained and at least 60/100 decisive length-matched pairs correct. Stay offline if any threshold fails; after a pass, randomize suggestions by call and measure signup by assignment.

## Likely questions

- **Is this just reply length?** Not exactly, but length is a strong baseline: they tie on raw pair agreement, while length leads after screening (23 vs 25 points on 38 retained pairs). That is one reason I keep the reward offline.
- **Why are the labels weak?** The receptive next turn is the only pre-signup signal; it arrives after the reply and selected pairs may differ in buyer intent. The signup check is retrospective and cannot establish lift.
- **Why not fine-tune the LLM?** The assignment asks for a reward design and says not to fine-tune an LLM. I trained only the linear reward head and kept the encoder frozen.
- **Where can the screen fail?** It relies on recognized phrase templates and exact authorized wording. The regression matrices show the tested behavior, not real-world error rates; independent evaluations remain open.
- **What is the honest headline?** Keep the reward offline. Screening improves safety and intended selections; the learned ranker contributes only two wins above chance on eligible pairs.
