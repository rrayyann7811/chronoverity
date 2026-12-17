# M3.1 validation calibration

Reranker `cross-encoder/ms-marco-MiniLM-L-6-v2`. Both logistic fits use only retrieval_val.jsonl. Similarity also uses the separate two-topic validation controls in similarity_val.jsonl (s01–s08). These are in-sample metrics. Both fits use balanced class weights. Brier is mean squared probability error before and after the logistic fit, before type rejection. Thresholds maximize balanced accuracy on the labeled candidates after type rejection for E.

| Setting | Threshold | Balanced accuracy | Brier before | Brier after | Positive / negative |
|---|---:|---:|---:|---:|---:|
| TAU_REL | 0.09373204188 | 0.972167 | 0.0138481 | 0.0265691 | 34 / 1006 |
| TAU_ANS | 0.5618616732 | 0.834355 | 0.0468268 | 0.1106194 | 34 / 614 |
| SIM_MIN | 0.7425095737 | 1.000000 | — | — | 3 / 5 |

## Conflict guard

The cutoff bisects the gap between the strongest negative and the weakest designed pair.

Designed pairs use their first body claims. Other rows are all non-designed pairs passing the top-ten, R, E, distinct-document, span and interval filters before the cosine test. THETA_CONTRA stays at 0.70.

| Source | Documents | BGE cosine |
|---|---|---:|
| Designed | library-blog / library-handbook | 0.7774063 |
| Designed | dress-news / dress-notice | 0.9074662 |
| Designed | reevaluation-exam / reevaluation-finance | 0.9218357 |
| v029 | canteen / registration-waiver | 0.4969937 |
| s02 | id-cards / reevaluation-exam | 0.7076128 |
| s02 | id-cards / reevaluation-finance | 0.6891332 |
| s04 | bus-routes / library-handbook | 0.4938068 |
| s08 | anti-ragging / merit-scholarship | 0.5845708 |
