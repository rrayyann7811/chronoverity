# Handwritten test errors

Probabilities follow CURRENT / OUTDATED / PERIOD_SPECIFIC / CONTESTED / INSUFFICIENT / UNSUPPORTED.

## q001 — How much attendance do I need to keep?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
V2 probabilities 0.092914 / 0.013333 / 0.009641 / 0.096356 / 0.700087 / 0.087669
V1 INSUFFICIENT. Probabilities 0.183830 / 0.084948 / 0.115527 / 0.049344 / 0.477868 / 0.088483

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, library-handbook, dress-notice |
| classifier-only | INSUFFICIENT | attendance-policy-v2, library-handbook, dress-notice |

## q003 — When does the central library open and close?

Expected CURRENT. Rules INSUFFICIENT. Classifier CURRENT.
V2 probabilities 0.940998 / 0.006964 / 0.002365 / 0.033728 / 0.013518 / 0.002428
V1 INSUFFICIENT. Probabilities 0.081995 / 0.027559 / 0.026413 / 0.007938 / 0.831356 / 0.024740

| Configuration | Prediction | Top document IDs |
|---|---|---|
| full-rules | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |
| classifier-v1-only | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |
| full-hybrid | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |

## q004 — Can I wear jeans to lectures?

Expected CURRENT. Rules CURRENT. Classifier UNSUPPORTED.
V2 probabilities 0.006518 / 0.006771 / 0.007539 / 0.020827 / 0.027073 / 0.931271
V1 INSUFFICIENT. Probabilities 0.117151 / 0.085048 / 0.107543 / 0.039910 / 0.537126 / 0.113222

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | dress-notice, attendance-policy-v2, merit-scholarship |
| classifier-only | UNSUPPORTED | dress-notice, attendance-policy-v2, merit-scholarship |

## q005 — What's the minimum percentage of classes I have to attend per subject?

Expected CURRENT. Rules CURRENT. Classifier CURRENT.
V2 probabilities 0.912452 / 0.007711 / 0.002465 / 0.033489 / 0.041424 / 0.002460
V1 INSUFFICIENT. Probabilities 0.295947 / 0.075175 / 0.096550 / 0.045830 / 0.432497 / 0.054001

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, dress-notice |

## q006 — Does KIT grade us on a curve or use fixed bands?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
V2 probabilities 0.061987 / 0.011231 / 0.011111 / 0.035418 / 0.857164 / 0.023089
V1 INSUFFICIENT. Probabilities 0.137494 / 0.060435 / 0.070897 / 0.025746 / 0.645464 / 0.059964

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | grading-v2, attendance-policy-v2, merit-scholarship |
| classifier-only | INSUFFICIENT | grading-v2, attendance-policy-v2, merit-scholarship |

## q007 — How late can I study inside the library?

Expected CURRENT. Rules INSUFFICIENT. Classifier UNSUPPORTED.
V2 probabilities 0.008926 / 0.008072 / 0.012194 / 0.018594 / 0.049712 / 0.902502
V1 INSUFFICIENT. Probabilities 0.032885 / 0.043342 / 0.043448 / 0.011409 / 0.761722 / 0.107194

| Configuration | Prediction | Top document IDs |
|---|---|---|
| full-rules | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |
| classifier-v1-only | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |
| classifier-only | UNSUPPORTED | library-handbook, attendance-policy-v2, grading-v2 |
| full-hybrid | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |

## q008 — Is there anywhere on campus with a dress code?

Expected CURRENT. Rules CURRENT. Classifier CURRENT.
V2 probabilities 0.894481 / 0.016495 / 0.006665 / 0.050599 / 0.026498 / 0.005262
V1 INSUFFICIENT. Probabilities 0.121959 / 0.103379 / 0.092589 / 0.037469 / 0.541005 / 0.103600

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | dress-notice, dress-news, library-blog |

## q009 — How much do I pay for a year in the hostel now?

Expected OUTDATED. Rules OUTDATED. Classifier OUTDATED.
V2 probabilities 0.106833 / 0.586916 / 0.009769 / 0.282984 / 0.005665 / 0.007834
V1 CURRENT. Probabilities 0.807998 / 0.012958 / 0.071574 / 0.039961 / 0.063752 / 0.003756

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2024-25, hostel-fee-2023-24, hostel-fee-2022-23 |
| classifier-v1-only | CURRENT | attendance-policy-v2, dress-notice, reevaluation-finance |

## q010 — Can I still take my exams online?

Expected OUTDATED. Rules OUTDATED. Classifier OUTDATED.
V2 probabilities 0.001722 / 0.991999 / 0.003902 / 0.000726 / 0.000802 / 0.000848
V1 CURRENT. Probabilities 0.566406 / 0.038657 / 0.103908 / 0.151001 / 0.113510 / 0.026517

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, reevaluation-exam, registration-waiver |
| classifier-v1-only | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |

## q011 — What's the current annual hostel charge?

Expected OUTDATED. Rules OUTDATED. Classifier CONTESTED.
V2 probabilities 0.091239 / 0.048079 / 0.001568 / 0.851394 / 0.003419 / 0.004301
V1 INSUFFICIENT. Probabilities 0.040126 / 0.310953 / 0.058405 / 0.003945 / 0.561964 / 0.024607

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2022-23, hostel-fee-2024-25 |
| classifier-v1-only | INSUFFICIENT | merit-scholarship, library-handbook, attendance-policy-v2 |
| classifier-only | CONTESTED | merit-scholarship, library-handbook, attendance-policy-v2 |

## q012 — Are we allowed to sit exams from home these days?

Expected OUTDATED. Rules OUTDATED. Classifier OUTDATED.
V2 probabilities 0.001351 / 0.992573 / 0.003404 / 0.000818 / 0.001018 / 0.000837
V1 CURRENT. Probabilities 0.629388 / 0.030431 / 0.084451 / 0.078058 / 0.158979 / 0.018693

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, dress-news, dress-notice |
| classifier-v1-only | CURRENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |

## q013 — How much should I budget for hostel fees this year?

Expected OUTDATED. Rules INSUFFICIENT. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.089751 / 0.174954 / 0.704916 / 0.016627 / 0.004713 / 0.009040
V1 PERIOD_SPECIFIC. Probabilities 0.085185 / 0.025816 / 0.844521 / 0.013920 / 0.022157 / 0.008402

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +authority+conflict | CURRENT | attendance-policy-v2, dress-notice, reevaluation-finance |
| full-rules | INSUFFICIENT | attendance-policy-v2, dress-notice, reevaluation-exam |
| classifier-v1-only | PERIOD_SPECIFIC | attendance-policy-v2, dress-notice, reevaluation-exam |
| classifier-only | PERIOD_SPECIFIC | attendance-policy-v2, dress-notice, reevaluation-exam |
| full-hybrid | INSUFFICIENT | attendance-policy-v2, dress-notice, reevaluation-exam |

## q014 — Does KIT still allow online examinations?

Expected OUTDATED. Rules OUTDATED. Classifier OUTDATED.
V2 probabilities 0.001424 / 0.993819 / 0.002248 / 0.000771 / 0.001025 / 0.000713
V1 INSUFFICIENT. Probabilities 0.168736 / 0.077102 / 0.116923 / 0.027680 / 0.545217 / 0.064343

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, wifi, reevaluation-exam |
| classifier-v1-only | INSUFFICIENT | reevaluation-exam, wifi, reevaluation-finance |

## q015 — What's the yearly room fee for hostel residents?

Expected OUTDATED. Rules OUTDATED. Classifier CONTESTED.
V2 probabilities 0.327815 / 0.249632 / 0.005510 / 0.405588 / 0.006063 / 0.005393
V1 OUTDATED. Probabilities 0.151486 / 0.401458 / 0.157906 / 0.006001 / 0.271375 / 0.011773

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |
| classifier-only | CONTESTED | attendance-policy-v2, library-handbook, merit-scholarship |

## q016 — Can I write my semester papers remotely now?

Expected OUTDATED. Rules CURRENT. Classifier INSUFFICIENT.
V2 probabilities 0.086457 / 0.020545 / 0.022171 / 0.083195 / 0.562393 / 0.225239
V1 INSUFFICIENT. Probabilities 0.119320 / 0.083441 / 0.098666 / 0.030184 / 0.588749 / 0.079640

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, online-exams, reevaluation-finance |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, wifi |
| +authority+conflict | CURRENT | reevaluation-exam, library-handbook, merit-scholarship |
| full-rules | CURRENT | merit-scholarship, dress-notice, reevaluation-exam |
| classifier-v1-only | INSUFFICIENT | merit-scholarship, dress-notice, reevaluation-exam |
| classifier-only | INSUFFICIENT | merit-scholarship, dress-notice, reevaluation-exam |
| full-hybrid | CURRENT | merit-scholarship, dress-notice, reevaluation-exam |

## q017 — What attendance did we need in 2021?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.001528 / 0.001727 / 0.992629 / 0.000697 / 0.001401 / 0.002018
V1 PERIOD_SPECIFIC. Probabilities 0.037480 / 0.054354 / 0.784711 / 0.014150 / 0.059073 / 0.050232

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | attendance-policy-v2, attendance-policy-v1, clubs |

## q018 — How much was the hostel fee for 2023-24?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.009192 / 0.003366 / 0.981447 / 0.001938 / 0.001740 / 0.002317
V1 PERIOD_SPECIFIC. Probabilities 0.056238 / 0.026728 / 0.790303 / 0.082669 / 0.019064 / 0.024998

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2022-23, hostel-fee-2023-24, hostel-fee-2024-25 |

## q019 — Do I have to pay the late registration fee right now?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.002874 / 0.012054 / 0.978099 / 0.000725 / 0.003764 / 0.002484
V1 PERIOD_SPECIFIC. Probabilities 0.120613 / 0.096352 / 0.438084 / 0.050712 / 0.193263 / 0.100976

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | registration-waiver, hostel-fee-2023-24, hostel-fee-2024-25 |

## q020 — How were grades decided in 2022?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.001720 / 0.002183 / 0.991020 / 0.000735 / 0.002312 / 0.002031
V1 PERIOD_SPECIFIC. Probabilities 0.027271 / 0.033511 / 0.847127 / 0.008386 / 0.053681 / 0.030024

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | grading-v2, grading-v1, reevaluation-finance |

## q021 — What did hostel residents pay for 2022-23?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.001566 / 0.001782 / 0.992278 / 0.000861 / 0.001110 / 0.002403
V1 PERIOD_SPECIFIC. Probabilities 0.040160 / 0.020667 / 0.854257 / 0.051168 / 0.014456 / 0.019292

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |

## q022 — How much did a hostel room cost for 2024-25?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier CURRENT.
V2 probabilities 0.443415 / 0.035123 / 0.368322 / 0.122892 / 0.011068 / 0.019180
V1 PERIOD_SPECIFIC. Probabilities 0.036366 / 0.017178 / 0.876357 / 0.043354 / 0.011987 / 0.014758

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2022-23, hostel-fee-2023-24, hostel-fee-2024-25 |
| classifier-only | CURRENT | hostel-fee-2024-25, attendance-policy-v2, library-handbook |

## q023 — Could students take exams online in 2021?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.001604 / 0.001551 / 0.992205 / 0.000787 / 0.001414 / 0.002440
V1 PERIOD_SPECIFIC. Probabilities 0.033352 / 0.026467 / 0.882710 / 0.019635 / 0.018142 / 0.019693

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, reevaluation-exam, reevaluation-finance |

## q024 — Is the late registration waiver still available?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.003445 / 0.006496 / 0.966501 / 0.001012 / 0.017668 / 0.004877
V1 INSUFFICIENT. Probabilities 0.086416 / 0.098599 / 0.202919 / 0.025373 / 0.495409 / 0.091284

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | registration-waiver, online-exams, wifi |
| classifier-v1-only | INSUFFICIENT | registration-waiver, merit-scholarship, attendance-policy-v2 |

## q025 — How much does re-evaluation cost for one paper?

Expected CONTESTED. Rules CONTESTED. Classifier CONTESTED.
V2 probabilities 0.004680 / 0.002451 / 0.000421 / 0.987853 / 0.001979 / 0.002615
V1 CONTESTED. Probabilities 0.207711 / 0.023327 / 0.036095 / 0.671809 / 0.040533 / 0.020526

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +authority+conflict | CURRENT | attendance-policy-v2, merit-scholarship, grading-v2 |

## q026 — What do I pay to get a paper re-evaluated?

Expected CONTESTED. Rules CONTESTED. Classifier CONTESTED.
V2 probabilities 0.004506 / 0.002442 / 0.000425 / 0.988097 / 0.001893 / 0.002638
V1 CONTESTED. Probabilities 0.215831 / 0.017544 / 0.028869 / 0.685910 / 0.036736 / 0.015109

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, online-exams |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |

## q027 — What's the revaluation charge per subject?

Expected CONTESTED. Rules INSUFFICIENT. Classifier UNSUPPORTED.
V2 probabilities 0.027783 / 0.013475 / 0.005573 / 0.185104 / 0.057794 / 0.710270
V1 CONTESTED. Probabilities 0.312918 / 0.026735 / 0.044631 / 0.544382 / 0.049342 / 0.021992

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2024-25 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |
| +authority+conflict | CURRENT | reevaluation-exam, attendance-policy-v2, merit-scholarship |
| full-rules | INSUFFICIENT | reevaluation-finance, attendance-policy-v2, reevaluation-exam |
| classifier-only | UNSUPPORTED | reevaluation-finance, attendance-policy-v2, reevaluation-exam |
| full-hybrid | INSUFFICIENT | reevaluation-finance, attendance-policy-v2, reevaluation-exam |

## q028 — How much should I send with my re-evaluation form for a single paper?

Expected CONTESTED. Rules INSUFFICIENT. Classifier CONTESTED.
V2 probabilities 0.009865 / 0.002221 / 0.000295 / 0.984108 / 0.001617 / 0.001894
V1 CONTESTED. Probabilities 0.087746 / 0.008545 / 0.011572 / 0.873312 / 0.012451 / 0.006375

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | INSUFFICIENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |

## q029 — I'm applying for re-evaluation. What's the fee per script?

Expected CONTESTED. Rules INSUFFICIENT. Classifier CONTESTED.
V2 probabilities 0.018808 / 0.003273 / 0.000539 / 0.969860 / 0.003720 / 0.003801
V1 CONTESTED. Probabilities 0.209375 / 0.059607 / 0.094580 / 0.500306 / 0.078104 / 0.058028

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, hostel-fee-2023-24 |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| full-rules | INSUFFICIENT | reevaluation-finance, reevaluation-exam, attendance-policy-v2 |

## q030 — What does KIT charge to re-evaluate one answer sheet?

Expected CONTESTED. Rules CURRENT. Classifier UNSUPPORTED.
V2 probabilities 0.009521 / 0.007034 / 0.008918 / 0.027015 / 0.064089 / 0.883423
V1 INSUFFICIENT. Probabilities 0.023963 / 0.026177 / 0.023135 / 0.005436 / 0.880077 / 0.041212

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, registration-waiver |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, registration-waiver |
| +authority+conflict | UNSUPPORTED | grading-v2, attendance-policy-v2, merit-scholarship |
| full-rules | CURRENT | grading-v2, attendance-policy-v2, merit-scholarship |
| classifier-v1-only | INSUFFICIENT | grading-v2, attendance-policy-v2, merit-scholarship |
| classifier-only | UNSUPPORTED | grading-v2, attendance-policy-v2, merit-scholarship |
| full-hybrid | CURRENT | grading-v2, attendance-policy-v2, merit-scholarship |

## q031 — How much will a fresh assessment of one paper cost me?

Expected CONTESTED. Rules CURRENT. Classifier UNSUPPORTED.
V2 probabilities 0.001605 / 0.002245 / 0.002914 / 0.006312 / 0.008512 / 0.978413
V1 INSUFFICIENT. Probabilities 0.086293 / 0.052558 / 0.064568 / 0.020507 / 0.693833 / 0.082242

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, id-cards |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | CURRENT | attendance-policy-v2, merit-scholarship, grading-v2 |
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, grading-v2 |
| classifier-only | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-hybrid | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |

## q032 — Which fee applies if I want one exam paper rechecked?

Expected CONTESTED. Rules CURRENT. Classifier CONTESTED.
V2 probabilities 0.182077 / 0.008400 / 0.002372 / 0.768822 / 0.028508 / 0.009821
V1 INSUFFICIENT. Probabilities 0.145025 / 0.112856 / 0.183721 / 0.079521 / 0.309635 / 0.169242

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, online-exams |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | CURRENT | reevaluation-exam, merit-scholarship, grading-v2 |
| classifier-v1-only | INSUFFICIENT | reevaluation-exam, merit-scholarship, grading-v2 |
| full-hybrid | CURRENT | reevaluation-exam, merit-scholarship, grading-v2 |

## q033 — What CGPA do I need for the merit scholarship?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier CURRENT.
V2 probabilities 0.460090 / 0.024313 / 0.011574 / 0.062132 / 0.432637 / 0.009255
V1 INSUFFICIENT. Probabilities 0.031948 / 0.014539 / 0.013245 / 0.004788 / 0.921306 / 0.014175

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, clubs, attendance-policy-v2 |
| +temporal | CURRENT | merit-scholarship, clubs, attendance-policy-v2 |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |
| classifier-only | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q034 — Is an 8.5 CGPA enough for a merit scholarship?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
V2 probabilities 0.206583 / 0.016008 / 0.008321 / 0.059368 / 0.698179 / 0.011541
V1 INSUFFICIENT. Probabilities 0.102686 / 0.082677 / 0.093834 / 0.042934 / 0.563892 / 0.113976

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, grading-v1 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, dress-notice |

## q035 — What's this year's merit scholarship cutoff?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.142710 / 0.009231 / 0.788239 / 0.006740 / 0.048177 / 0.004902
V1 INSUFFICIENT. Probabilities 0.040415 / 0.038898 / 0.064800 / 0.004821 / 0.829942 / 0.021125

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v1, registration-waiver |
| +temporal | CURRENT | merit-scholarship, registration-waiver, canteen |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, dress-notice |
| classifier-only | PERIOD_SPECIFIC | merit-scholarship, attendance-policy-v2, dress-notice |

## q036 — How high does my CGPA have to be for the merit award?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
V2 probabilities 0.087154 / 0.027770 / 0.028207 / 0.072612 / 0.493191 / 0.291067
V1 INSUFFICIENT. Probabilities 0.030294 / 0.015179 / 0.011108 / 0.003234 / 0.930638 / 0.009548

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, attendance-policy-v1 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, anti-ragging |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q037 — Can I qualify for the merit scholarship with a 9 CGPA?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
V2 probabilities 0.184938 / 0.024737 / 0.010670 / 0.083991 / 0.678461 / 0.017202
V1 INSUFFICIENT. Probabilities 0.116345 / 0.056661 / 0.082723 / 0.026686 / 0.657373 / 0.060212

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, anti-ragging, sports |
| +temporal | CURRENT | merit-scholarship, anti-ragging, sports |
| +authority+conflict | CURRENT | merit-scholarship, dress-notice, attendance-policy-v2 |

## q038 — What's the lowest CGPA the merit scholarship accepts?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
V2 probabilities 0.080321 / 0.022291 / 0.021166 / 0.047898 / 0.763835 / 0.064489
V1 INSUFFICIENT. Probabilities 0.032564 / 0.019923 / 0.017058 / 0.006202 / 0.902669 / 0.021584

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, hostel-fee-2022-23 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q039 — Where exactly is the CGPA bar for a merit scholarship this year?

Expected INSUFFICIENT. Rules CURRENT. Classifier PERIOD_SPECIFIC.
V2 probabilities 0.043156 / 0.004650 / 0.871477 / 0.003938 / 0.070461 / 0.006318
V1 INSUFFICIENT. Probabilities 0.165762 / 0.027312 / 0.226127 / 0.012377 / 0.554232 / 0.014190

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, grading-v1, canteen |
| +temporal | CURRENT | merit-scholarship, canteen, reevaluation-finance |
| +authority+conflict | CURRENT | merit-scholarship, library-handbook, grading-v2 |
| full-rules | CURRENT | merit-scholarship, reevaluation-finance, reevaluation-exam |
| classifier-only | PERIOD_SPECIFIC | merit-scholarship, reevaluation-finance, reevaluation-exam |
| full-hybrid | CURRENT | merit-scholarship, reevaluation-finance, reevaluation-exam |

## q040 — Would a CGPA of 8 get me past the merit scholarship threshold?

Expected INSUFFICIENT. Rules CURRENT. Classifier INSUFFICIENT.
V2 probabilities 0.195691 / 0.019038 / 0.010944 / 0.069819 / 0.689060 / 0.015448
V1 INSUFFICIENT. Probabilities 0.136338 / 0.109044 / 0.157212 / 0.070027 / 0.380601 / 0.146777

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |
| full-rules | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |
| full-hybrid | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q041 — What's KIT's placement rate?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.048977 / 0.018503 / 0.014354 / 0.131165 / 0.167027 / 0.619974
V1 INSUFFICIENT. Probabilities 0.056711 / 0.056960 / 0.061005 / 0.017032 / 0.703986 / 0.104307

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, dress-notice, grading-v2 |

## q042 — How much do faculty members earn?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.030710 / 0.017227 / 0.018518 / 0.062097 / 0.188675 / 0.682772
V1 INSUFFICIENT. Probabilities 0.019763 / 0.023269 / 0.017061 / 0.004696 / 0.889735 / 0.045475

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, dress-notice |

## q043 — Which companies visited for campus placements?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.025868 / 0.013565 / 0.016267 / 0.050462 / 0.160407 / 0.733431
V1 INSUFFICIENT. Probabilities 0.041514 / 0.090996 / 0.082460 / 0.024464 / 0.427755 / 0.332811

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | dress-notice, attendance-policy-v2, registration-waiver |

## q044 — What's the monthly salary of a professor at KIT?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.024196 / 0.008910 / 0.015500 / 0.044313 / 0.171096 / 0.735985
V1 INSUFFICIENT. Probabilities 0.037694 / 0.019521 / 0.017110 / 0.004054 / 0.899680 / 0.021942

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, grading-v2, reevaluation-exam |

## q045 — Who won the last cricket World Cup?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.001636 / 0.002567 / 0.003173 / 0.005867 / 0.005420 / 0.981337
V1 INSUFFICIENT. Probabilities 0.021877 / 0.044165 / 0.022070 / 0.004514 / 0.824125 / 0.083249

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, library-handbook, merit-scholarship |

## q046 — How far is Mars from Earth?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.144885 / 0.038876 / 0.036131 / 0.156677 / 0.233085 / 0.390345
V1 INSUFFICIENT. Probabilities 0.085405 / 0.059672 / 0.067874 / 0.018836 / 0.682410 / 0.085803

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, library-handbook, merit-scholarship |

## q047 — What's the weather in Mumbai today?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
V2 probabilities 0.293136 / 0.044648 / 0.029181 / 0.184743 / 0.363214 / 0.085079
V1 INSUFFICIENT. Probabilities 0.012943 / 0.062217 / 0.024016 / 0.004879 / 0.688276 / 0.207669

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | sports, attendance-policy-v2, library-handbook |
| classifier-only | INSUFFICIENT | sports, attendance-policy-v2, library-handbook |

## q048 — How do I make sourdough bread?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier UNSUPPORTED.
V2 probabilities 0.001706 / 0.002596 / 0.003231 / 0.006098 / 0.007352 / 0.979018
V1 INSUFFICIENT. Probabilities 0.129312 / 0.033898 / 0.040403 / 0.013663 / 0.749611 / 0.033113

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-v1-only | INSUFFICIENT | attendance-policy-v2, library-handbook, grading-v2 |
