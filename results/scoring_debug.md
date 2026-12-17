# M3 scoring responses

Real-model responses from `POST /api/debug/score`. Scores have six significant digits. A dash denotes null.

## 1. What are the library timings?

As of 2026-12-15.

Content query — What are the library timings?

### evidence

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| library-handbook | 0.00373647 | 1 | 0.9 | 0.999813 | 0 | 0.586448 | 08:00 to 22:00 daily | — |
| merit-scholarship | 1.52467e-05 | 1 | 0.9 | 9.85962e-08 | 0 | 0.335006 | 2024-05-12 | — |
| grading-v2 | 1.29184e-05 | 1 | 0.9 | 1.91887e-08 | 0 | 0.335005 | 2024-06-12 | — |
| dress-notice | 1.26202e-05 | 1 | 0.9 | 1.85426e-08 | 0 | 0.335005 | 2023-01-01 | — |
| registration-waiver | 2.76762e-05 | 1 | 0.85 | 1.91374e-08 | 0 | 0.327511 | 2026-10-22 | — |
| canteen | 1.39132e-05 | 1 | 0.7 | 6.89535e-09 | 0 | 0.305006 | 2024-06-10 | — |

### set_aside

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| library-blog | 0.00019482 | 1 | 0.3 | 0.937669 | 0 | 0.479495 | 1. Library hours The central library is open 24×7 | overridden_by_authority |
| hostel-fee-2024-25 | 1.70981e-05 | 0.232173 | 0.85 | 3.65049e-09 | 0 | 0.173941 | 2024-06-10 | expired |
| grading-v1 | 1.28966e-05 | 0.0854115 | 0.9 | 4.59395e-09 | 0 | 0.152087 | 2018-06-12 | expired |
| hostel-fee-2023-24 | 1.62423e-05 | 0.0854115 | 0.85 | 2.61672e-09 | 0 | 0.144589 | 1 July 2023 to 30 June 2024 | expired |
| attendance-policy-v1 | 2.15591e-05 | 0.0313352 | 0.9 | 8.08513e-09 | 0 | 0.141276 | 2019-06-15 | expired |
| online-exams | 4.9842e-05 | 0.00702062 | 0.9 | 7.05773e-09 | 0 | 0.136424 | 2020-03-29 | expired |
| hostel-fee-2022-23 | 1.62597e-05 | 0.0313352 | 0.85 | 4.30048e-09 | 0 | 0.133774 | 1 July 2022 to 30 June 2023 | expired |

### conflicts

```json
[
  {
    "chunk_a": "library-handbook#1",
    "chunk_b": "library-blog#1",
    "sentence_a": "1. Library hours The central library is open only from 08:00 to 22:00 daily.",
    "sentence_b": "1. Library hours The central library is open 24×7.",
    "contradiction_prob": 0.9986201524734497,
    "resolved": true,
    "resolution": "authority",
    "winner": "library-handbook#1"
  }
]
```

## 2. Are students allowed to wear jeans on campus?

As of 2026-12-15.

Content query — Are students allowed to wear jeans on campus?

### evidence

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| dress-notice | 0.999068 | 1 | 0.9 | 0.999763 | 0 | 0.984568 | Dress code Jeans are permitted on campus | — |
| merit-scholarship | 1.64248e-05 | 1 | 0.9 | 7.67877e-10 | 0 | 0.335007 | 2024-05-12 | — |
| attendance-policy-v2 | 1.60233e-05 | 1 | 0.9 | 2.46009e-10 | 0 | 0.335006 | Students who changed sections should obtain a signed extract from the previous instructor for the weeks concerned | — |
| grading-v2 | 1.54366e-05 | 1 | 0.9 | 2.52781e-10 | 0 | 0.335006 | 2024-06-12 | — |
| reevaluation-exam | 1.58248e-05 | 1 | 0.85 | 1.31195e-10 | 0 | 0.327506 | ## 3. Correspondence Keep a copy of the acknowledgement until the entry appears in your student ledger. | — |
| reevaluation-finance | 1.55968e-05 | 1 | 0.85 | 2.13952e-10 | 0 | 0.327506 | 2025-01-12 | — |

### set_aside

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| dress-news | 0.99942 | 1 | 0.5 | 0.999889 | 0 | 0.92474 | banned on campus | overridden_by_authority |
| grading-v1 | 1.49908e-05 | 0.0854115 | 0.9 | 1.47563e-10 | 0 | 0.152088 | 2018-06-12 | expired |
| attendance-policy-v1 | 1.64682e-05 | 0.0313352 | 0.9 | 2.98347e-10 | 0 | 0.141274 | 2019-06-15 | expired |
| online-exams | 0.000154951 | 0.00702062 | 0.9 | 3.86323e-10 | 0 | 0.136466 | The permission lapses at the end of the stated period without a further order | expired |
| hostel-fee-2022-23 | 1.59034e-05 | 0.0313352 | 0.85 | 3.34917e-10 | 0 | 0.133773 | 2022-06-10 | expired |

### conflicts

```json
[
  {
    "chunk_a": "dress-notice#1",
    "chunk_b": "dress-news#1",
    "sentence_a": "1. Dress code Jeans are permitted on campus.",
    "sentence_b": "1. Dress code Jeans are banned on campus.",
    "contradiction_prob": 0.9993007183074951,
    "resolved": true,
    "resolution": "authority",
    "winner": "dress-notice#1"
  }
]
```

## 3. What is the fee for re-evaluation of an answer script?

As of 2026-12-15.

Content query — What is the fee for re-evaluation of an answer script?

### evidence

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| reevaluation-exam | 0.999797 | 1 | 0.85 | 0.982055 | 0.996841 | 0.67388 | ₹500 per paper | — |
| reevaluation-finance | 0.999846 | 1 | 0.85 | 0.935683 | 0.996841 | 0.662307 | ₹750 per paper | — |
| dress-notice | 1.26397e-05 | 1 | 0.9 | 0.00010364 | 0 | 0.335031 | The office will record the reply against the original request for future reference | — |
| merit-scholarship | 1.29441e-05 | 1 | 0.9 | 1.02381e-06 | 0 | 0.335005 | The office will record the reply against the original request for future reference | — |
| attendance-policy-v2 | 1.26781e-05 | 1 | 0.9 | 9.70556e-08 | 0 | 0.335005 | The office will record the reply against the original request for future reference | — |
| grading-v2 | 1.26292e-05 | 1 | 0.9 | 3.61836e-08 | 0 | 0.335005 | The office will record the reply against the original request for future reference | — |

### set_aside

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| hostel-fee-2024-25 | 2.43212e-05 | 0.232173 | 0.85 | 2.98185e-09 | 0 | 0.173944 | 3. Correspondence Keep a copy of the acknowledgement until the entry appears in your student ledger | expired |
| grading-v1 | 1.23485e-05 | 0.0854115 | 0.9 | 3.30755e-07 | 0 | 0.152087 | The office will record the reply against the original request for future reference | expired |
| hostel-fee-2023-24 | 2.79021e-05 | 0.0854115 | 0.85 | 4.05705e-09 | 0 | 0.144593 | ₹65,000 | expired |
| attendance-policy-v1 | 1.265e-05 | 0.0313352 | 0.9 | 3.25312e-06 | 0 | 0.141273 | The office will record the reply against the original request for future reference | expired |
| online-exams | 1.27297e-05 | 0.00702062 | 0.9 | 3.22654e-08 | 0 | 0.136409 | The office will record the reply against the original request for future reference | expired |
| hostel-fee-2022-23 | 2.31196e-05 | 0.0313352 | 0.85 | 4.78757e-09 | 0 | 0.133776 | ₹60,000 | expired |

### conflicts

```json
[
  {
    "chunk_a": "reevaluation-exam#1",
    "chunk_b": "reevaluation-finance#1",
    "sentence_a": "1. Reevaluation fee The re-evaluation fee is ₹500 per paper.",
    "sentence_b": "1. Reevaluation fee The re-evaluation fee is ₹750 per paper.",
    "contradiction_prob": 0.9968414306640625,
    "resolved": false,
    "resolution": null,
    "winner": null
  }
]
```

## 4. What CGPA do I need for the merit scholarship?

As of 2026-12-15.

Content query — What CGPA do I need for the merit scholarship?

### evidence

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| merit-scholarship | 0.99149 | 1 | 0.9 | 1.16107e-05 | 0 | 0.731599 | cut-off | — |
| attendance-policy-v2 | 1.70322e-05 | 1 | 0.9 | 1.89289e-08 | 0 | 0.335007 | ATTENDANCE-POLICY-V2 | — |
| grading-v2 | 1.55169e-05 | 1 | 0.9 | 9.34414e-09 | 0 | 0.335006 | Revised Course Grading Scheme | — |
| dress-notice | 1.40978e-05 | 1 | 0.9 | 1.96241e-08 | 0 | 0.335006 | DRESS-NOTICE | — |
| registration-waiver | 1.45022e-05 | 1 | 0.85 | 7.59016e-07 | 0 | 0.327506 | Guidance for students Complete the course selection sheet and obtain the adviser’s endorsement | — |
| reevaluation-finance | 1.45671e-05 | 1 | 0.85 | 2.3916e-08 | 0 | 0.327506 | REEVALUATION-FINANCE | — |

### set_aside

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| hostel-fee-2024-25 | 1.3546e-05 | 0.232173 | 0.85 | 6.3323e-10 | 0 | 0.17394 | Guidance for students Use the payment link printed on your allotment advice | expired |
| grading-v1 | 1.53344e-05 | 0.0854115 | 0.9 | 8.52094e-09 | 0 | 0.152088 | Course Grade Moderation | expired |
| attendance-policy-v1 | 1.52556e-05 | 0.0313352 | 0.9 | 3.7704e-08 | 0 | 0.141273 | ATTENDANCE-POLICY-V1 | expired |
| online-exams | 1.47533e-05 | 0.00702062 | 0.9 | 7.87948e-10 | 0 | 0.13641 | Emergency Arrangements for Examinations | expired |
| hostel-fee-2022-23 | 1.401e-05 | 0.0313352 | 0.85 | 1.43511e-09 | 0 | 0.133773 | Kestrelwood Institute of Technology | expired |

### conflicts

```json
[]
```

## 5. What was the attendance rule in 2021?

Explicit range from 2021-01-01 through 2021-12-31.

Content query — What was the attendance rule?

### evidence

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| attendance-policy-v1 | 0.0433024 | 1 | 0.9 | 0.999986 | 0 | 0.602317 | 75% in each course | — |
| online-exams | 1.77182e-05 | 1 | 0.9 | 0.000269011 | 0 | 0.335074 | The permission lapses at the end of the stated period without a further order | — |
| grading-v1 | 1.32216e-05 | 1 | 0.9 | 5.28052e-06 | 0 | 0.335007 | The board must record its reasons for treating a small elective group separately from the larger compulsory courses | — |
| lost-property | 1.26428e-05 | 0.0847124 | 0.2 | 0.000242909 | 0 | 0.0470083 | Guidance for students Tell the volunteer where you last saw the item and describe a feature that is not visible in the register | — |
| printing | 1.15881e-05 | 0.0849448 | 0.2 | 2.05704e-07 | 0 | 0.0469937 | Please do not post personal details on the public discussion board | — |

### set_aside

| doc_id | R | T | A | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---:|---:|---|---|
| attendance-policy-v2 | 0.0920018 | 0.223436 | 0.9 | 0.999961 | 0 | 0.466478 | 80% in each course | future |
| hostel-fee-2022-23 | 1.35955e-05 | 0.607362 | 0.85 | 4.39466e-08 | 0 | 0.248978 | Guidance for students Present the allotment letter at the hostel counter to obtain a bank challan | future |
| bus-routes | 1.24042e-05 | 0.0863527 | 0.7 | 0.264382 | 0 | 0.188371 | Guidance for students Show your bus pass to the conductor before taking a seat | future |
| hostel-fee-2023-24 | 1.39088e-05 | 0.223436 | 0.85 | 6.37079e-08 | 0 | 0.172193 | Guidance for students Download the demand slip from the residence portal after confirming your allotment | future |
| library-handbook | 1.35816e-05 | 0.134965 | 0.9 | 8.23684e-06 | 0 | 0.162 | Readers must leave the building at closing time | future |
| merit-scholarship | 1.43369e-05 | 0.0819726 | 0.9 | 3.71979e-05 | 0 | 0.15141 | Guidance for students Obtain the application form from the welfare office and attach a certified transcript | future |
| grading-v2 | 1.4132e-05 | 0.0819726 | 0.9 | 1.66219e-06 | 0 | 0.151401 | The performance of classmates does not change the boundaries | future |
| reevaluation-exam | 1.31261e-05 | 0.048309 | 0.85 | 3.16147e-07 | 0 | 0.137167 | Guidance for students List each subject code on a separate line of the review form | future |
| reevaluation-finance | 1.27664e-05 | 0.048045 | 0.85 | 6.68397e-08 | 0 | 0.137114 | Enter the roll number exactly as it appears on the grade sheet | future |
| registration-waiver | 1.42676e-05 | 0.00792006 | 0.85 | 5.75815e-06 | 0 | 0.129091 | Guidance for students Complete the course selection sheet and obtain the adviser’s endorsement | future |
| sports | 1.53222e-05 | 0.0861165 | 0.7 | 0.00050471 | 0 | 0.122356 | one hour at a time | future |
| wifi | 1.28046e-05 | 0.0865896 | 0.7 | 3.83475e-07 | 0 | 0.122323 | Guidance for students Select KIT Student from the network list and sign in with your institute account | future |
| clubs | 1.58551e-05 | 0.0858808 | 0.7 | 0.000265465 | 0 | 0.122249 | availability | future |
| dress-news | 1.50007e-05 | 0.19752 | 0.5 | 0.0111452 | 0 | 0.117296 | Guidance for students The student association has asked readers to send questions to its representatives before the next open meeting | future |
| library-blog | 1.23548e-05 | 0.111718 | 0.3 | 1.5411e-06 | 0 | 0.0673489 | Guidance for students Carry a light sweater if you plan to sit near the air vents | future |

### conflicts

```json
[]
```
