# The Nuts Conjecture: where does fairness make a sequence predictable?

[日本語](README.ja.md)

Look at a finite run of a 0/1 sequence. When does its structure narrow down what comes next, and when is there nothing to read? This repository holds the proofs, counterexamples, exact computations and sealed test cases of an independent, designer-led research project on that boundary.

**The conjecture.** For some non-trivial classes of processes, two kinds of structure in the observed prefix, taken together, predict the future better than a stated baseline: how stable the frequencies stay under different selection rules (von Mises' collectives), and where the sequence can be cut fairly (necklace splitting). The [full definition](research/nuts-conjecture.md) has four parts.

It is not a claim about independent coins. For a fair independent coin, every feature of the past improves the next prediction by exactly 0, and this is the negative control throughout.

## The question that is still open

Cut any even-length window of the sequence in the middle and compare the number of 1s on the two sides. Call the sequence **C-fair** if the two counts never differ by more than C, in any window.

| Assumption on a stationary process | Best possible Brier risk for the next symbol after n observations | Status |
| --- | --- | --- |
| 1-fair | at most 3 log₂(n+1) / (4(n+1)), so it goes to 0 | proved |
| 2-fair | some process with frequency 1/2 stays at 1/8 or above for every n | proved |
| A fair division merely exists (Alon's theorem) | nothing is excluded; a fair coin stays at 1/4 | proved |

So fairness that is strict enough fixes the future almost completely, and fairness that only exists fixes nothing. What happens in between is the problem:

1. **Predictability as a function of C.** For each C ≥ 2, find upper and lower bounds on the risk that remains over stationary C-fair processes.
2. **Both clues, without periodicity.** Construct a non-periodic class in which the selection feature and the fair-cut feature are each necessary for the prediction, arising from the selections and cuts themselves and not from an arbitrary split of one coordinate. Or prove that no such class exists. For a periodic family this is proved.
3. **Efficiency.** Do these features reach a given risk with fewer observations, states or operations than standard predictors such as context trees? This is shown neither way. It should be settled with preregistered, unused data.

These are open within this project. Parts may already be known in the literature on balanced words, discrepancy or constrained coding.

## What is proved

| Result | Content | File |
| --- | --- | --- |
| Periodic family, both clues needed | For 0²ᵏ1²ᵏ repeated from an unknown uniform phase (k ≥ 2), the current symbol, one selected symbol and the fair-cut position together give risk 0. Dropping either clue leaves positive risk: (2k−1)/(4k²) with neither, (k−1)/(2k²) without the cut, 1/(4k) without the selection. | [cyclic-necklace-synergy](research/cyclic-necklace-synergy-nuts-theorem.md) |
| Band | In two families whose running deviation stays in a band, the distance from its lowest and highest points so far gives the same prediction as the full history. | [band](research/band-nuts-theorem.md) |
| Unknown rotation | For rotation processes with an unknown rotation number, the current symbol plus cut features beats the current symbol alone, and its risk goes to 0. | [unknown-rotation](research/unknown-rotation-nuts-theorem.md) |
| Fair cut | For rotation processes with a known rotation number, the imbalances of all half-window cuts determine the observed sequence unless they are all 0. | [fair-cut](research/fair-cut-nuts-theorem.md) |
| Fairness as the premise | A stationary process is 1-fair exactly when it is a mixture of rotation processes with uniform phase. The table above comes from here. | [necklace-premise](research/necklace-premise-nuts-theorem.md) |

## What is not claimed

- **No novelty.** The theorems are corollaries of known theory (balanced words, rotations, proper scoring rules, causal states). See the [map to existing research](research/nuts-conjecture-existing-research-map-20261125.md).
- **No gain over the full history.** No feature can beat the optimal prediction from the whole observed prefix, and none is claimed to.
- **The baselines matter.** In the periodic family the improvement is over the current symbol alone. The current symbol plus the run length already reaches risk 0 there.
- **The full conjecture is proved only for the periodic family.** Six-sided dice, non-periodic classes and real-world data are open.
- **No human peer review.** The proofs and code were produced with AI agents under human direction. "Commander", "Architect", "Proposer", "Coder" and "Reviewer" in the documents are AI agent roles, and "independent review" means review by a separate agent.

## Check it yourself

Python 3.10+ and Node 20+, no packages to install.

```bash
python3 verify.py            # 794 unit tests and 340 registered cases
python3 verify.py --holdout  # 94 cases drawn after the source files were sealed
```

Each of the four 2026-11 theorems has two implementations, Python and Node, in exact arithmetic. `verify.py` recomputes every case in both and passes only if both match the stored SHA-256. The holdout cases re-evaluate proved formulas at new parameters. They test the code and the stated conditions, and they are not statistical replication. For three of the 94, the pass/fail outcome was already implied by earlier runs ([errata, item 9](research/necklace-premise-nuts-theorem-errata.md)).

## Layout

| Path | Content |
| --- | --- |
| `research/` | Theorems and their errata (in Japanese). Sealed documents are kept unedited, so corrections live in the `-errata.md` files. |
| `experiments/`, `tests/` | Exact implementations and their tests |
| `results/` | Exact results, preregistrations and holdout records |
| `tasks/` | Case lists and the proof proposals the tests read |

Some links in the documents point to internal working records that are not included here.
