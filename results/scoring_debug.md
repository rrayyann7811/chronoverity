# M3.1 debug scoring report

Each table contains every returned item. Values have six significant digits. A dash means null.

## 1. What are the library timings?

As of 2026-12-15.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| library-handbook | 0.611298 | 0.980469 | 0 | 0.824636 | 08:00 to 22:00 daily | — |
| registration-waiver | 0.0578134 | 0.121223 | 0 | 0.380931 | 1 November 2026 through 31 March 2027 | — |
| merit-scholarship | 0.0381325 | 0.077969 | 0 | 0.369745 | each application cycle | — |
| dress-notice | 0.034786 | 0.074645 | 0 | 0.367576 | The office will record the reply against the original request for future reference | — |
| grading-v2 | 0.0351363 | 0.0616951 | 0 | 0.364478 | Each letter grade corresponds to a fixed band of marks published in the course outline | — |
| bus-routes | 0.035366 | 0.133897 | 0 | 0.352621 | 07:20 | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| library-blog | 0.21582 | 0.827406 | 0 | 0.538179 | 24×7 | overridden_by_authority |
| hostel-fee-2024-25 | 0.0426789 | 0.135504 | 0 | 0.224882 | 1 July 2024 to 30 June 2025 | expired |
| online-exams | 0.0963122 | 0.122855 | 0 | 0.205643 | 1 April 2020 through 31 December 2021 | expired |
| hostel-fee-2023-24 | 0.0409631 | 0.123721 | 0 | 0.191898 | 1 July 2023 to 30 June 2024 | expired |
| hostel-fee-2022-23 | 0.0412619 | 0.140393 | 0 | 0.18537 | 1 July 2022 to 30 June 2023 | expired |
| attendance-policy-v1 | 0.0459119 | 0.088639 | 0 | 0.181792 | 75% in each course. The class teacher shall count sessions actually conducted, including make-up classes entered in the timetable | expired |
| grading-v1 | 0.0360732 | 0.0605693 | 0 | 0.181654 | Parallel sections following the same syllabus | expired |

### conflicts

```json
[
  {
    "chunk_a": "library-handbook#1",
    "chunk_b": "library-blog#1",
    "sentence_a": "The central library is open only from 08:00 to 22:00 daily.",
    "sentence_b": "The central library is open 24×7.",
    "contradiction_prob": 0.9981797933578491,
    "resolved": true,
    "resolution": "authority",
    "winner": "library-handbook#1"
  }
]
```

## 2. Are students allowed to wear jeans on campus?

As of 2026-12-15.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| dress-notice | 0.999832 | 0.97979 | 0 | 0.97988 | Jeans are permitted on campus | — |
| sports | 0.0872872 | 0.327287 | 0 | 0.421737 | shoes with non-marking soles | — |
| wifi | 0.224331 | 0.0680099 | 0 | 0.411735 | Shared laboratory computers do not use this allowance | — |
| attendance-policy-v2 | 0.0371072 | 0.0815832 | 0 | 0.370239 | Students who changed sections should obtain a signed extract from the previous instructor for the weeks concerned | — |
| merit-scholarship | 0.0364379 | 0.0689405 | 0 | 0.36681 | Students seeking clarification may write through their class adviser, quoting the relevant clause. | — |
| grading-v2 | 0.0362048 | 0.0514102 | 0 | 0.362334 | Students seeking clarification may write through their class adviser, quoting the relevant clause. | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| dress-news | 0.999922 | 0.982313 | 0 | 0.920547 | banned | overridden_by_authority |
| online-exams | 0.202171 | 0.0681156 | 0 | 0.234301 | The permission lapses at the end of the stated period without a further order | expired |
| grading-v1 | 0.0368138 | 0.0564354 | 0 | 0.180917 | Students seeking clarification may write through their class adviser, quoting the relevant clause. | expired |
| attendance-policy-v1 | 0.0390159 | 0.0793724 | 0 | 0.176716 | For a student admitted after the first teaching day, the register begins on the date recorded in the admission order | expired |
| hostel-fee-2022-23 | 0.0356188 | 0.0555067 | 0 | 0.161891 | If a debit appears twice, attach both transaction references to a single request. | expired |

### conflicts

```json
[
  {
    "chunk_a": "dress-notice#1",
    "chunk_b": "dress-news#1",
    "sentence_a": "Jeans are permitted on campus.",
    "sentence_b": "Jeans are banned on campus.",
    "contradiction_prob": 0.999270498752594,
    "resolved": true,
    "resolution": "authority",
    "winner": "dress-notice#1"
  }
]
```

## 3. What is the fee for re-evaluation of an answer script?

As of 2026-12-15.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| reevaluation-exam | 0.999937 | 0.956201 | 0.996473 | 0.667583 | ₹500 per paper | — |
| reevaluation-finance | 0.999948 | 0.918724 | 0.996473 | 0.658218 | ₹750 per paper | — |
| id-cards | 0.052539 | 0.143171 | 0 | 0.361808 | ₹100 | — |
| grading-v2 | 0.0362314 | 0 | 0 | 0.349493 | Guidance | — |
| attendance-policy-v2 | 0.0354702 | 0 | 0 | 0.349188 | The office will record the reply against the original request for future reference | — |
| merit-scholarship | 0.0345209 | 0 | 0 | 0.348808 | Guidance | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| hostel-fee-2024-25 | 0.0631014 | 0 | 0 | 0.199175 | Keep a copy of the acknowledgement until the entry appears in your student ledger | expired |
| hostel-fee-2023-24 | 0.0665794 | 0 | 0 | 0.171214 | Keep a copy of the acknowledgement until the entry appears in your student ledger | expired |
| grading-v1 | 0.0340833 | 0 | 0 | 0.165716 | The office will record the reply against the original request for future reference | expired |
| hostel-fee-2022-23 | 0.0612803 | 0 | 0 | 0.158279 | The accounts assistant will reconcile the entries with the bank statement before issuing a written reply | expired |
| attendance-policy-v1 | 0.0328875 | 0 | 0 | 0.154422 | The office will record the reply against the original request for future reference | expired |
| online-exams | 0.0347779 | 0 | 0 | 0.150315 | The office will record the reply against the original request for future reference | expired |

### conflicts

```json
[
  {
    "chunk_a": "reevaluation-exam#1",
    "chunk_b": "reevaluation-finance#1",
    "sentence_a": "The re-evaluation fee is ₹500 per paper.",
    "sentence_b": "The re-evaluation fee is ₹750 per paper.",
    "contradiction_prob": 0.9964726567268372,
    "resolved": false,
    "resolution": null,
    "winner": null
  }
]
```

## 4. What CGPA do I need for the merit scholarship?

As of 2026-12-15.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| merit-scholarship | 0.999397 | 0 | 0 | 0.734759 | cut-off | — |
| attendance-policy-v2 | 0.0463117 | 0 | 0 | 0.353525 | Minimum Attendance Policy | — |
| grading-v2 | 0.0428457 | 0 | 0 | 0.352138 | Revised Course Grading Scheme | — |
| dress-notice | 0.0386254 | 0 | 0 | 0.35045 | Campus Attire and Laboratory Safety | — |
| reevaluation-finance | 0.0413487 | 0 | 0 | 0.344039 | Re-evaluation of Answer Scripts — Finance Office | — |
| reevaluation-exam | 0.0404103 | 0 | 0 | 0.343664 | Guidance | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| hostel-fee-2024-25 | 0.0370888 | 0 | 0 | 0.18877 | allotment advice | expired |
| grading-v1 | 0.0458991 | 0 | 0 | 0.170442 | Course Grade Moderation | expired |
| attendance-policy-v1 | 0.0434698 | 0 | 0 | 0.158655 | Minimum Attendance Policy | expired |
| online-exams | 0.0390644 | 0 | 0 | 0.15203 | Guidance | expired |
| hostel-fee-2022-23 | 0.0379798 | 0 | 0 | 0.148959 | bank challan | expired |

### conflicts

```json
[]
```

Scholarship span check — answer type mismatch.

## 5. What was the attendance rule in 2021?

Calendar year 2021.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| attendance-policy-v1 | 0.963512 | 0.980608 | 0 | 0.965557 | 75% in each course | — |
| online-exams | 0.0495929 | 0.752283 | 0 | 0.542908 | The permission lapses at the end of the stated period without a further order | — |
| grading-v1 | 0.0404136 | 0.296385 | 0 | 0.425262 | The board must record its reasons for treating a small elective group separately from the larger compulsory courses | — |
| lost-property | 0.034304 | 0.596572 | 0 | 0.209807 | Once the guard confirms the match | — |
| printing | 0.0316175 | 0.225756 | 0 | 0.116075 | Please do not post personal details on the public discussion board | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| attendance-policy-v2 | 0.978312 | 0.97568 | 0 | 0.814932 | 80% in each course | future |
| sports | 0.042258 | 0.822017 | 0 | 0.344631 | one hour at a time | future |
| bus-routes | 0.0312858 | 0.774708 | 0 | 0.328462 | Guidance for students | future |
| hostel-fee-2022-23 | 0.0364782 | 0.24475 | 0 | 0.324751 | allotment letter at the hostel counter to obtain a bank challan | future |
| merit-scholarship | 0.0390996 | 0.565928 | 0 | 0.308516 | Guidance | future |
| registration-waiver | 0.0398602 | 0.521628 | 0 | 0.275435 | late registration fee is waived | future |
| clubs | 0.0468978 | 0.506482 | 0 | 0.267556 | An outgoing convenor should hand the meeting book and any keys to the adviser before leaving office at the end of term | future |
| hostel-fee-2023-24 | 0.0379181 | 0.285473 | 0 | 0.258723 | confirming your allotment | future |
| library-handbook | 0.0371615 | 0.290133 | 0 | 0.249391 | Readers must leave the building at closing time | future |
| grading-v2 | 0.039178 | 0.241828 | 0 | 0.227523 | absolute grading | future |
| dress-news | 0.0441882 | 0.365302 | 0 | 0.223505 | asked readers to send questions to its representatives before the next open meeting | future |
| wifi | 0.0345795 | 0.332538 | 0 | 0.219284 | Guidance | future |
| reevaluation-exam | 0.0388825 | 0.236885 | 0 | 0.211936 | The accounts assistant will reconcile the entries with the bank statement before issuing a written reply | future |
| reevaluation-finance | 0.0376031 | 0.188217 | 0 | 0.199205 | The accounts assistant will reconcile the entries with the bank statement before issuing a written reply | future |
| library-blog | 0.0326026 | 0.187285 | 0 | 0.127206 | Carry a light sweater if you plan to sit near the air vents | future |

### conflicts

```json
[]
```

## 6. What was the attendance rule in 2023?

Calendar year 2023.

### evidence

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| attendance-policy-v2 | 0.978312 | 0.97568 | 0 | 0.970245 | 80% in each course | — |
| attendance-policy-v1 | 0.963512 | 0.980608 | 0 | 0.965557 | 75% in each course | — |
| grading-v1 | 0.0404136 | 0.296385 | 0 | 0.425262 | The board must record its reasons for treating a small elective group separately from the larger compulsory courses | — |
| hostel-fee-2023-24 | 0.0379181 | 0.285473 | 0 | 0.414036 | confirming your allotment | — |
| hostel-fee-2022-23 | 0.0364782 | 0.24475 | 0 | 0.403279 | allotment letter at the hostel counter to obtain a bank challan | — |
| dress-news | 0.0441882 | 0.365302 | 0 | 0.384001 | asked readers to send questions to its representatives before the next open meeting | — |

### set_aside

| doc_id | R | E | C | S | answer_span | set_aside_reason |
|---|---:|---:|---:|---:|---|---|
| sports | 0.042258 | 0.822017 | 0 | 0.454671 | one hour at a time | future |
| bus-routes | 0.0312858 | 0.774708 | 0 | 0.438804 | Guidance for students | future |
| library-handbook | 0.0371615 | 0.290133 | 0 | 0.421851 | Readers must leave the building at closing time | future |
| online-exams | 0.0495929 | 0.752283 | 0 | 0.416283 | The permission lapses at the end of the stated period without a further order | expired |
| merit-scholarship | 0.0390996 | 0.565928 | 0 | 0.413262 | Guidance | future |
| clubs | 0.0468978 | 0.506482 | 0 | 0.377295 | An outgoing convenor should hand the meeting book and any keys to the adviser before leaving office at the end of term | future |
| grading-v2 | 0.039178 | 0.241828 | 0 | 0.332268 | absolute grading | future |
| wifi | 0.0345795 | 0.332538 | 0 | 0.329929 | Guidance | future |
| registration-waiver | 0.0398602 | 0.521628 | 0 | 0.285555 | late registration fee is waived | future |
| reevaluation-exam | 0.0388825 | 0.236885 | 0 | 0.273666 | The accounts assistant will reconcile the entries with the bank statement before issuing a written reply | future |
| library-blog | 0.0326026 | 0.187285 | 0 | 0.26996 | Carry a light sweater if you plan to sit near the air vents | future |
| reevaluation-finance | 0.0376031 | 0.188217 | 0 | 0.260597 | The accounts assistant will reconcile the entries with the bank statement before issuing a written reply | future |

### conflicts

```json
[]
```
