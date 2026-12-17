# M3 validation calibration

Only retrieval_val.jsonl was used. Relevance uses one maximum per query including set-aside candidates. Answerability uses one observation per gold chunk. Thresholds maximize balanced accuracy at score midpoints, taking the lowest tied cutoff.

| Setting | Threshold | True positives | True negatives | Balanced accuracy |
|---|---:|---:|---:|---:|
| TAU_REL | 0.0007822239173 | 30/32 | 12/12 | 0.9688 |
| TAU_ANS | 2.939060637e-06 | 30/34 | 6/8 | 0.8162 |

## Contradiction check

The first sentence under clause 1 of each current or undated notice tests NLI directly. The last column shows the maximum over eligible QA pairs on validation queries. A dash means the pair never passed the detector filters.

| Document pair | Primary claims | Eligible QA |
|---|---:|---:|
| dress-news / dress-notice | 0.999270 | — |
| library-blog / library-handbook | 0.998180 | — |
| reevaluation-exam / reevaluation-finance | 0.996473 | 0.996841 |
| canteen / lost-property | 0.999562 | — |
| lost-property / printing | 0.999192 | — |
| gardens / lost-property | 0.999159 | — |
| bus-routes / gardens | 0.999123 | — |
| gardens / sports | 0.998977 | — |

Highest non-designed pairs passing QA filters across validation queries

- online-exams / printing (0.980623)
- merit-scholarship / wifi (0.034130)
- merit-scholarship / registration-waiver (0.010691)
- registration-waiver / wifi (0.004190)

Keep THETA_CONTRA at 0.70. Three designed pairs are too few to fit a reliable cutoff. Lowering it cannot recover pairs rejected before NLI, and unrelated claims can also receive high contradiction scores.
