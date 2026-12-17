# Handwritten test errors

Probabilities follow CURRENT / OUTDATED / PERIOD_SPECIFIC / CONTESTED / INSUFFICIENT / UNSUPPORTED.

## q001 — How much attendance do I need to keep?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.183830 / 0.084948 / 0.115527 / 0.049344 / 0.477868 / 0.088483

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, library-handbook, dress-notice |

## q003 — When does the central library open and close?

Expected CURRENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.081995 / 0.027559 / 0.026413 / 0.007938 / 0.831356 / 0.024740

| Configuration | Prediction | Top document IDs |
|---|---|---|
| full-rules | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |
| classifier-only | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |
| full-hybrid | INSUFFICIENT | library-handbook, library-blog, attendance-policy-v2 |

## q004 — Can I wear jeans to lectures?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.117151 / 0.085048 / 0.107543 / 0.039910 / 0.537126 / 0.113222

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | dress-notice, attendance-policy-v2, merit-scholarship |

## q005 — What's the minimum percentage of classes I have to attend per subject?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.295947 / 0.075175 / 0.096550 / 0.045830 / 0.432497 / 0.054001

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, dress-notice |

## q006 — Does KIT grade us on a curve or use fixed bands?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.137494 / 0.060435 / 0.070897 / 0.025746 / 0.645464 / 0.059964

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | grading-v2, attendance-policy-v2, merit-scholarship |

## q007 — How late can I study inside the library?

Expected CURRENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.032885 / 0.043342 / 0.043448 / 0.011409 / 0.761722 / 0.107194

| Configuration | Prediction | Top document IDs |
|---|---|---|
| full-rules | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |
| classifier-only | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |
| full-hybrid | INSUFFICIENT | library-handbook, attendance-policy-v2, grading-v2 |

## q008 — Is there anywhere on campus with a dress code?

Expected CURRENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.121959 / 0.103379 / 0.092589 / 0.037469 / 0.541005 / 0.103600

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | dress-notice, dress-news, library-blog |

## q009 — How much do I pay for a year in the hostel now?

Expected OUTDATED. Rules OUTDATED. Classifier CURRENT.
Probabilities 0.807998 / 0.012958 / 0.071574 / 0.039961 / 0.063752 / 0.003756

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2024-25, hostel-fee-2023-24, hostel-fee-2022-23 |
| classifier-only | CURRENT | attendance-policy-v2, dress-notice, reevaluation-finance |

## q010 — Can I still take my exams online?

Expected OUTDATED. Rules OUTDATED. Classifier CURRENT.
Probabilities 0.566406 / 0.038657 / 0.103908 / 0.151001 / 0.113510 / 0.026517

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, reevaluation-exam, registration-waiver |
| classifier-only | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |

## q011 — What's the current annual hostel charge?

Expected OUTDATED. Rules OUTDATED. Classifier INSUFFICIENT.
Probabilities 0.040126 / 0.310953 / 0.058405 / 0.003945 / 0.561964 / 0.024607

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2022-23, hostel-fee-2024-25 |
| classifier-only | INSUFFICIENT | merit-scholarship, library-handbook, attendance-policy-v2 |

## q012 — Are we allowed to sit exams from home these days?

Expected OUTDATED. Rules OUTDATED. Classifier CURRENT.
Probabilities 0.629388 / 0.030431 / 0.084451 / 0.078058 / 0.158979 / 0.018693

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, dress-news, dress-notice |
| classifier-only | CURRENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |

## q013 — How much should I budget for hostel fees this year?

Expected OUTDATED. Rules INSUFFICIENT. Classifier PERIOD_SPECIFIC.
Probabilities 0.082787 / 0.025829 / 0.847633 / 0.013607 / 0.021745 / 0.008400

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +authority+conflict | CURRENT | attendance-policy-v2, dress-notice, reevaluation-finance |
| full-rules | INSUFFICIENT | attendance-policy-v2, dress-notice, reevaluation-exam |
| classifier-only | PERIOD_SPECIFIC | attendance-policy-v2, dress-notice, reevaluation-exam |
| full-hybrid | INSUFFICIENT | attendance-policy-v2, dress-notice, reevaluation-exam |

## q014 — Does KIT still allow online examinations?

Expected OUTDATED. Rules OUTDATED. Classifier INSUFFICIENT.
Probabilities 0.168736 / 0.077102 / 0.116923 / 0.027680 / 0.545217 / 0.064343

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, wifi, reevaluation-exam |
| classifier-only | INSUFFICIENT | reevaluation-exam, wifi, reevaluation-finance |

## q015 — What's the yearly room fee for hostel residents?

Expected OUTDATED. Rules OUTDATED. Classifier OUTDATED.
Probabilities 0.151486 / 0.401458 / 0.157906 / 0.006001 / 0.271375 / 0.011773

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |

## q016 — Can I write my semester papers remotely now?

Expected OUTDATED. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.119320 / 0.083441 / 0.098666 / 0.030184 / 0.588749 / 0.079640

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, online-exams, reevaluation-finance |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, wifi |
| +authority+conflict | CURRENT | reevaluation-exam, library-handbook, merit-scholarship |
| full-rules | CURRENT | merit-scholarship, dress-notice, reevaluation-exam |
| classifier-only | INSUFFICIENT | merit-scholarship, dress-notice, reevaluation-exam |
| full-hybrid | CURRENT | merit-scholarship, dress-notice, reevaluation-exam |

## q017 — What attendance did we need in 2021?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.037480 / 0.054354 / 0.784711 / 0.014150 / 0.059073 / 0.050232

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | attendance-policy-v2, attendance-policy-v1, clubs |

## q018 — How much was the hostel fee for 2023-24?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.056238 / 0.026728 / 0.790303 / 0.082669 / 0.019064 / 0.024998

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2022-23, hostel-fee-2023-24, hostel-fee-2024-25 |

## q019 — Do I have to pay the late registration fee right now?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.120613 / 0.096352 / 0.438084 / 0.050712 / 0.193263 / 0.100976

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | registration-waiver, hostel-fee-2023-24, hostel-fee-2024-25 |

## q020 — How were grades decided in 2022?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.027271 / 0.033511 / 0.847127 / 0.008386 / 0.053681 / 0.030024

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | grading-v2, grading-v1, reevaluation-finance |

## q021 — What did hostel residents pay for 2022-23?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.040160 / 0.020667 / 0.854257 / 0.051168 / 0.014456 / 0.019292

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2023-24, hostel-fee-2024-25, hostel-fee-2022-23 |

## q022 — How much did a hostel room cost for 2024-25?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.036366 / 0.017178 / 0.876357 / 0.043354 / 0.011987 / 0.014758

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | hostel-fee-2022-23, hostel-fee-2023-24, hostel-fee-2024-25 |

## q023 — Could students take exams online in 2021?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier PERIOD_SPECIFIC.
Probabilities 0.033352 / 0.026467 / 0.882710 / 0.019635 / 0.018142 / 0.019693

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | online-exams, reevaluation-exam, reevaluation-finance |

## q024 — Is the late registration waiver still available?

Expected PERIOD_SPECIFIC. Rules PERIOD_SPECIFIC. Classifier INSUFFICIENT.
Probabilities 0.086416 / 0.098599 / 0.202919 / 0.025373 / 0.495409 / 0.091284

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | registration-waiver, online-exams, wifi |
| classifier-only | INSUFFICIENT | registration-waiver, merit-scholarship, attendance-policy-v2 |

## q025 — How much does re-evaluation cost for one paper?

Expected CONTESTED. Rules CONTESTED. Classifier CONTESTED.
Probabilities 0.207711 / 0.023327 / 0.036095 / 0.671809 / 0.040533 / 0.020526

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| +authority+conflict | CURRENT | attendance-policy-v2, merit-scholarship, grading-v2 |

## q026 — What do I pay to get a paper re-evaluated?

Expected CONTESTED. Rules CONTESTED. Classifier CONTESTED.
Probabilities 0.215831 / 0.017544 / 0.028869 / 0.685910 / 0.036736 / 0.015109

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, online-exams |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |

## q027 — What's the revaluation charge per subject?

Expected CONTESTED. Rules INSUFFICIENT. Classifier CONTESTED.
Probabilities 0.312918 / 0.026735 / 0.044631 / 0.544382 / 0.049342 / 0.021992

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2024-25 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |
| +authority+conflict | CURRENT | reevaluation-exam, attendance-policy-v2, merit-scholarship |
| full-rules | INSUFFICIENT | reevaluation-finance, attendance-policy-v2, reevaluation-exam |
| full-hybrid | INSUFFICIENT | reevaluation-finance, attendance-policy-v2, reevaluation-exam |

## q028 — How much should I send with my re-evaluation form for a single paper?

Expected CONTESTED. Rules INSUFFICIENT. Classifier CONTESTED.
Probabilities 0.087746 / 0.008545 / 0.011572 / 0.873312 / 0.012451 / 0.006375

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | INSUFFICIENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |
| full-hybrid | INSUFFICIENT | reevaluation-exam, reevaluation-finance, attendance-policy-v2 |

## q029 — I'm applying for re-evaluation. What's the fee per script?

Expected CONTESTED. Rules INSUFFICIENT. Classifier CONTESTED.
Probabilities 0.209375 / 0.059607 / 0.094580 / 0.500306 / 0.078104 / 0.058028

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, hostel-fee-2023-24 |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, id-cards |
| full-rules | INSUFFICIENT | reevaluation-finance, reevaluation-exam, attendance-policy-v2 |
| full-hybrid | INSUFFICIENT | reevaluation-finance, reevaluation-exam, attendance-policy-v2 |

## q030 — What does KIT charge to re-evaluate one answer sheet?

Expected CONTESTED. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.023963 / 0.026177 / 0.023135 / 0.005436 / 0.880077 / 0.041212

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-finance, reevaluation-exam, registration-waiver |
| +temporal | CURRENT | reevaluation-finance, reevaluation-exam, registration-waiver |
| +authority+conflict | UNSUPPORTED | grading-v2, attendance-policy-v2, merit-scholarship |
| full-rules | CURRENT | grading-v2, attendance-policy-v2, merit-scholarship |
| classifier-only | INSUFFICIENT | grading-v2, attendance-policy-v2, merit-scholarship |
| full-hybrid | CURRENT | grading-v2, attendance-policy-v2, merit-scholarship |

## q031 — How much will a fresh assessment of one paper cost me?

Expected CONTESTED. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.086293 / 0.052558 / 0.064568 / 0.020507 / 0.693833 / 0.082242

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, hostel-fee-2022-23 |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, id-cards |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | CURRENT | attendance-policy-v2, merit-scholarship, grading-v2 |
| classifier-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-hybrid | CURRENT | attendance-policy-v2, merit-scholarship, grading-v2 |

## q032 — Which fee applies if I want one exam paper rechecked?

Expected CONTESTED. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.145025 / 0.112856 / 0.183721 / 0.079521 / 0.309635 / 0.169242

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | reevaluation-exam, reevaluation-finance, online-exams |
| +temporal | CURRENT | reevaluation-exam, reevaluation-finance, registration-waiver |
| +authority+conflict | UNSUPPORTED | attendance-policy-v2, merit-scholarship, grading-v2 |
| full-rules | CURRENT | reevaluation-exam, merit-scholarship, grading-v2 |
| classifier-only | INSUFFICIENT | reevaluation-exam, merit-scholarship, grading-v2 |
| full-hybrid | CURRENT | reevaluation-exam, merit-scholarship, grading-v2 |

## q033 — What CGPA do I need for the merit scholarship?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.031948 / 0.014539 / 0.013245 / 0.004788 / 0.921306 / 0.014175

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, clubs, attendance-policy-v2 |
| +temporal | CURRENT | merit-scholarship, clubs, attendance-policy-v2 |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q034 — Is an 8.5 CGPA enough for a merit scholarship?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.102686 / 0.082677 / 0.093834 / 0.042934 / 0.563892 / 0.113976

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, grading-v1 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, dress-notice |

## q035 — What's this year's merit scholarship cutoff?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.040286 / 0.039487 / 0.066024 / 0.004756 / 0.828452 / 0.020995

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v1, registration-waiver |
| +temporal | CURRENT | merit-scholarship, registration-waiver, canteen |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, dress-notice |

## q036 — How high does my CGPA have to be for the merit award?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.030294 / 0.015179 / 0.011108 / 0.003234 / 0.930638 / 0.009548

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, attendance-policy-v1 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, anti-ragging |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q037 — Can I qualify for the merit scholarship with a 9 CGPA?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.116345 / 0.056661 / 0.082723 / 0.026686 / 0.657373 / 0.060212

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, anti-ragging, sports |
| +temporal | CURRENT | merit-scholarship, anti-ragging, sports |
| +authority+conflict | CURRENT | merit-scholarship, dress-notice, attendance-policy-v2 |

## q038 — What's the lowest CGPA the merit scholarship accepts?

Expected INSUFFICIENT. Rules INSUFFICIENT. Classifier INSUFFICIENT.
Probabilities 0.032564 / 0.019923 / 0.017058 / 0.006202 / 0.902669 / 0.021584

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, hostel-fee-2022-23 |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q039 — Where exactly is the CGPA bar for a merit scholarship this year?

Expected INSUFFICIENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.163707 / 0.027762 / 0.231994 / 0.012235 / 0.550040 / 0.014263

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, grading-v1, canteen |
| +temporal | CURRENT | merit-scholarship, canteen, reevaluation-finance |
| +authority+conflict | CURRENT | merit-scholarship, library-handbook, grading-v2 |
| full-rules | CURRENT | merit-scholarship, reevaluation-finance, reevaluation-exam |
| full-hybrid | CURRENT | merit-scholarship, reevaluation-finance, reevaluation-exam |

## q040 — Would a CGPA of 8 get me past the merit scholarship threshold?

Expected INSUFFICIENT. Rules CURRENT. Classifier INSUFFICIENT.
Probabilities 0.136338 / 0.109044 / 0.157212 / 0.070027 / 0.380601 / 0.146777

| Configuration | Prediction | Top document IDs |
|---|---|---|
| vanilla | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +temporal | CURRENT | merit-scholarship, attendance-policy-v2, registration-waiver |
| +authority+conflict | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |
| full-rules | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |
| full-hybrid | CURRENT | merit-scholarship, attendance-policy-v2, grading-v2 |

## q041 — What's KIT's placement rate?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.056711 / 0.056960 / 0.061005 / 0.017032 / 0.703986 / 0.104307

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, dress-notice, grading-v2 |

## q042 — How much do faculty members earn?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.019763 / 0.023269 / 0.017061 / 0.004696 / 0.889735 / 0.045475

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, merit-scholarship, dress-notice |

## q043 — Which companies visited for campus placements?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.041514 / 0.090996 / 0.082460 / 0.024464 / 0.427755 / 0.332811

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | dress-notice, attendance-policy-v2, registration-waiver |

## q044 — What's the monthly salary of a professor at KIT?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.037694 / 0.019521 / 0.017110 / 0.004054 / 0.899680 / 0.021942

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, grading-v2, reevaluation-exam |

## q045 — Who won the last cricket World Cup?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.021877 / 0.044165 / 0.022070 / 0.004514 / 0.824125 / 0.083249

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, library-handbook, merit-scholarship |

## q046 — How far is Mars from Earth?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.085405 / 0.059672 / 0.067874 / 0.018836 / 0.682410 / 0.085803

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, library-handbook, merit-scholarship |

## q047 — What's the weather in Mumbai today?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.012943 / 0.062217 / 0.024016 / 0.004879 / 0.688276 / 0.207669

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | sports, attendance-policy-v2, library-handbook |

## q048 — How do I make sourdough bread?

Expected UNSUPPORTED. Rules UNSUPPORTED. Classifier INSUFFICIENT.
Probabilities 0.129312 / 0.033898 / 0.040403 / 0.013663 / 0.749611 / 0.033113

| Configuration | Prediction | Top document IDs |
|---|---|---|
| classifier-only | INSUFFICIENT | attendance-policy-v2, library-handbook, grading-v2 |
