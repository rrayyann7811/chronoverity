# End-to-end demo check

Rules mode. Latencies include cold starts and verification. Support scores the displayed answer. Failed generations are retried once. **True** in fallback_used marks extractive replacement. Unsupported questions skip verification.

## mock — 12/12

| Question | Expected | Actual | Answer (160 chars) | Support | first_attempt_support | fallback_used | passed | Regenerated | ms |
|---|---|---|---|---:|---:|---|---|---|---:|
| How much attendance do I need to keep? | CURRENT | CURRENT | The minimum attendance requirement is 80% in each course [1]. | 1.000 | 1.000 | False | True | False | 7056 |
| Are our grades still based on the rest of the class or is it absolute grading now? | CURRENT | CURRENT | The institute follows absolute grading [1]. | 1.000 | 1.000 | False | True | False | 465 |
| How much do I pay for a year in the hostel now? | OUTDATED | OUTDATED | The annual hostel fee for 2024-25 is ₹70,000 [1]. This document is valid from 2024-07-01 to 2025-06-30 [1]. This may no longer apply [1]. | 1.000 | 1.000 | False | True | False | 730 |
| Can I still take my exams online? | OUTDATED | OUTDATED | Students may take examinations online from 1 April 2020 through 31 December 2021 [1]. This document is valid from 2020-04-01 to 2021-12-31 [1]. This may no long | 1.000 | 1.000 | False | True | False | 638 |
| What attendance did we need in 2021? | PERIOD_SPECIFIC | PERIOD_SPECIFIC | The minimum attendance requirement is 75% in each course [1]. This document is valid from 2019-07-01 to 2023-06-30 [1]. | 1.000 | 1.000 | False | True | False | 629 |
| Do I have to pay the late registration fee right now? | PERIOD_SPECIFIC | PERIOD_SPECIFIC | The late registration fee is waived from 1 November 2026 through 31 March 2027 inclusive [1]. This document is valid from 2026-11-01 to 2027-03-31 [1]. | 1.000 | 1.000 | False | True | False | 672 |
| How much does re-evaluation cost for one paper? | CONTESTED | CONTESTED | This document was issued by Examination Cell on 2025-01-10 [1]. The re-evaluation fee is ₹500 per paper [1]. This document is valid from 2025-01-10 to further n | 1.000 | 1.000 | False | True | False | 1429 |
| What do I pay to get a paper re-evaluated? | CONTESTED | CONTESTED | This document was issued by Examination Cell on 2025-01-10 [1]. The re-evaluation fee is ₹500 per paper [1]. This document is valid from 2025-01-10 to further n | 1.000 | 1.000 | False | True | False | 1391 |
| What CGPA do I need for the merit scholarship? | INSUFFICIENT | INSUFFICIENT | The CGPA cut-off is notified annually by the Scholarship Committee [1]. The requested detail is missing from this evidence [1]. | 1.000 | 1.000 | False | True | False | 464 |
| Is an 8.5 CGPA enough for a merit scholarship? | INSUFFICIENT | INSUFFICIENT | The institute offers a merit scholarship to continuing students [1]. The requested detail is missing from this evidence [1]. | 1.000 | 1.000 | False | True | False | 451 |
| What's KIT's placement rate? | UNSUPPORTED | UNSUPPORTED | The knowledge base does not cover this question. | — | — | False | — | — | 254 |
| Who won the last cricket World Cup? | UNSUPPORTED | UNSUPPORTED | The knowledge base does not cover this question. | — | — | False | — | — | 256 |

## real — 12/12

| Question | Expected | Actual | Answer (160 chars) | Support | first_attempt_support | fallback_used | passed | Regenerated | ms |
|---|---|---|---|---:|---:|---|---|---|---:|
| How much attendance do I need to keep? | CURRENT | CURRENT | The policy is issued by the Academic Council of Kestrelwood Institute of Technology. This document was published on 2023-06-15. This document is valid from 2023 | 0.750 | 0.750 | False | True | False | 4321 |
| Are our grades still based on the rest of the class or is it absolute grading now? | CURRENT | CURRENT | The institute follows absolute grading, where each letter grade corresponds to a fixed band of marks published in the course outline and the performance of clas | 1.000 | 1.000 | False | True | False | 2032 |
| How much do I pay for a year in the hostel now? | OUTDATED | OUTDATED | The annual hostel fee for 2024-25 is ₹70,000 [1]. This document is valid from 2024-07-01 to 2025-06-30 [1]. This may no longer apply [1]. | 1.000 | 1.000 | False | True | False | 1492 |
| Can I still take my exams online? | OUTDATED | OUTDATED | Students may take examinations online from 1 April 2020 through 31 December 2021 [1]. The permission lapses at the end of the stated period without a further or | 1.000 | 1.000 | False | True | False | 1430 |
| What attendance did we need in 2021? | PERIOD_SPECIFIC | PERIOD_SPECIFIC | The minimum attendance requirement is 75% in each course [1]. This document is valid from 2019-07-01 to 2023-06-30 [1]. | 1.000 | 1.000 | False | True | False | 1362 |
| Do I have to pay the late registration fee right now? | PERIOD_SPECIFIC | PERIOD_SPECIFIC | The late registration fee is waived from 1 November 2026 through 31 March 2027 inclusive [1]. This document is valid from 2026-11-01 to 2027-03-31 [1]. Therefor | 0.667 | 0.667 | False | True | False | 2754 |
| How much does re-evaluation cost for one paper? | CONTESTED | CONTESTED | This document was issued by Examination Cell [1]. The re-evaluation fee is ₹500 per paper [1]. This document was issued by Finance Office [2]. The re-evaluation | 0.750 | 0.750 | False | True | False | 2357 |
| What do I pay to get a paper re-evaluated? | CONTESTED | CONTESTED | This document was issued by Examination Cell [1]. The re-evaluation fee is ₹500 per paper [1]. This document was issued by Finance Office [2]. The re-evaluation | 1.000 | 1.000 | False | True | False | 47440 |
| What CGPA do I need for the merit scholarship? | INSUFFICIENT | INSUFFICIENT | The CGPA cut-off is notified annually by the Scholarship Committee [1]. The evidence does not specify the exact CGPA required for the merit scholarship. | 1.000 | 0.000 | False | True | True | 4229 |
| Is an 8.5 CGPA enough for a merit scholarship? | INSUFFICIENT | INSUFFICIENT | The document states that “The CGPA cut-off is notified annually by the Scholarship Committee” [1]. The evidence does not specify the actual CGPA cut-off value f | 1.000 | 1.000 | False | True | False | 1820 |
| What's KIT's placement rate? | UNSUPPORTED | UNSUPPORTED | The knowledge base does not cover this question. | — | — | False | — | — | 255 |
| Who won the last cricket World Cup? | UNSUPPORTED | UNSUPPORTED | The knowledge base does not cover this question. | — | — | False | — | — | 253 |
