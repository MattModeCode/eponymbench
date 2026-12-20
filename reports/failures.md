# Failure examples

Ten failures per system from the test and free-form notes at threshold 0.5, grouped by cause and drawn from each cause in turn. The scored word is in **bold**.


## Presidio

246 failures in all.


**Condition removed although the sentence says it is a disease** (78 in all)

- `eb-0003` …598725. / Reviewed Ms. Oliver, a 49-year-old woman. Older notes mention **Graves**' disease, although the original report is not available. / Safety-net a… (removed as PERSON)
- `eb-0144` …lix Williamson, 66, attends for review. Family history is notable for **Barrett** esophagus in a first-degree relative. / Imaging was requested and is bo… (removed as PERSON)

**Condition removed in a free-form note** (20 in all)

- `nat-05` …x8. Path back today - intestinal metaplasia, no dysplasia. So this is **Barrett**'s, long segment. PPI bid, repeat scope in 3 yrs. (removed as PERSON)
- `nat-09` …stable, hearing aids both sides. Mom says he is more tired this week. **Hunter** clinic at the children's hospital wants a repeat echo before the next… (removed as PERSON)

**Condition removed in a note that also names the patient** (47 in all)

- `eb-0034` … 6445498. / The patient is an 81-year-old man. Mr. Graves asked whether **Graves** was the cause of his symptoms. / Sleep has improved. BP 115/67, pulse 6… (removed as PERSON)

**Condition removed where only the next sentence decides** (77 in all)

- `eb-0025` …13. MRN 3463813. / 59-year-old woman, seen for review. Team asked about **Graves** again. It could explain these findings, but other causes are more lik… (removed as PERSON)

**Name left visible despite a clear name cue** (4 in all)

- `eb-1124` …2-06-02. MRN 2930691. / The patient is a 31-year-old man. PATIENT NAME: **KLINEFELTER**, HIROSHI / Eating and drinking normally. Routine bloods are unremarkabl…

**Name left visible in a free-form note** (6 in all)

- `nat-02` …han gestational thyrotoxicosis. Start PTU, recheck in 2 wks. Spoke w/ **Graves** from OB who will arrange growth scans.

**Name left visible in a note that also names the condition** (3 in all)

- `eb-0033` …e 2024-04-03. MRN 1992853. / The patient is a 35-year-old man. Patient: **Graves**, David. PMH: Graves, hypertension. / Chest clear, abdomen soft and non-…

**Name left visible where only the next sentence decides** (11 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## Presidio + lexicon filter

169 failures in all.


**Condition removed although the sentence says it is a disease** (22 in all)

- `eb-0504` …12-22. MRN 6652294. / Nikhil Curtis, 58, attends for review. DIAGNOSIS: **EDWARDS**' SYNDROME / Repeat bloods in 9 weeks. Imaging was requested and is book… (removed as PERSON)
- `eb-1044` …144. / Ms. Gordon is a 54-year-old woman. Family history is notable for **Merkel**'s cell carcinoma in a first-degree relative. / Sleep has improved. Vacc… (removed as PERSON)

**Condition removed in a free-form note** (20 in all)

- `nat-05` …x8. Path back today - intestinal metaplasia, no dysplasia. So this is **Barrett**'s, long segment. PPI bid, repeat scope in 3 yrs. (removed as PERSON)
- `nat-09` …stable, hearing aids both sides. Mom says he is more tired this week. **Hunter** clinic at the children's hospital wants a repeat echo before the next… (removed as PERSON)

**Condition removed in a note that also names the patient** (26 in all)

- `eb-0034` … 6445498. / The patient is an 81-year-old man. Mr. Graves asked whether **Graves** was the cause of his symptoms. / Sleep has improved. BP 115/67, pulse 6… (removed as PERSON)

**Condition removed where only the next sentence decides** (77 in all)

- `eb-0025` …13. MRN 3463813. / 59-year-old woman, seen for review. Team asked about **Graves** again. It could explain these findings, but other causes are more lik… (removed as PERSON)

**Name left visible despite a clear name cue** (4 in all)

- `eb-1124` …2-06-02. MRN 2930691. / The patient is a 31-year-old man. PATIENT NAME: **KLINEFELTER**, HIROSHI / Eating and drinking normally. Routine bloods are unremarkabl…

**Name left visible in a free-form note** (6 in all)

- `nat-02` …han gestational thyrotoxicosis. Start PTU, recheck in 2 wks. Spoke w/ **Graves** from OB who will arrange growth scans.

**Name left visible in a note that also names the condition** (3 in all)

- `eb-0033` …e 2024-04-03. MRN 1992853. / The patient is a 35-year-old man. Patient: **Graves**, David. PMH: Graves, hypertension. / Chest clear, abdomen soft and non-…

**Name left visible where only the next sentence decides** (11 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## Stanford de-identifier

109 failures in all.


**Condition removed although the sentence says it is a disease** (1 in all)

- `eb-1407` … 2024-08-09. MRN 1419471. / Ms. Hernandez is a 56-year-old woman. Known **Christmas**', followed by the specialist clinic since 2017. / Follow-up in 4 weeks … (removed as HOSPITAL)

**Condition removed in a free-form note** (4 in all)

- `nat-18` … Edwards (social work), palliative care, chaplain. Karyotype confirms **Edwards**. Parents asked for comfort-focused care and time at home if possible. (removed as HCW)
- `nat-24` … for fever, injection kit if vomiting. She wears a bracelet that says **ADDISON**. Partner Kim can give the injection. (removed as HCW)

**Condition removed in a note that also names the patient** (14 in all)

- `eb-0178` …88794. / 67-year-old man, seen for review. Patient: Barrett, Kofi. PMH: **Barrett**, gout. / Repeat bloods in 5 weeks. Vaccinations are up to date. / Santiag… (removed as HCW)
- `eb-0394` …26010. / The patient is an 85-year-old man. Patient: Hunter, Paul. PMH: **Hunter**, osteoarthritis. / Repeat bloods in 11 weeks. Eating and drinking norma… (removed as HCW)

**Condition removed where only the next sentence decides** (18 in all)

- `eb-0172` …ord 9715649. / 83-year-old man, seen for review. Discussed at handover: **Barrett**. It was first diagnosed in 2005 and the treatment has not changed. / BP… (removed as HCW)

**Name left visible despite a clear name cue** (1 in all)

- `eb-1276` …, 2023-08-01. Record 5152365. / The patient is a 33-year-old woman. Ms. **Fabry** presents with a new rash. / Follow-up in 6 weeks or sooner if symptoms …

**Name left visible in a free-form note** (7 in all)

- `nat-20` Derm: new plaques on arms + neck, bx taken. Will phone **Sweet** with the result, best number is the mobile. Pred 40 in the meantime.

**Name left visible in a note that also names the condition** (1 in all)

- `eb-1473` …3-06-22. Record 5124170. / The patient is a 35-year-old woman. Patient: **Crohn**, Beatriz. PMH: Crohn, gout. / Weight is stable since the last visit. Pa…

**Name left visible where only the next sentence decides** (63 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## Stanford + lexicon filter

103 failures in all.


**Condition removed although the sentence says it is a disease** (1 in all)

- `eb-1407` … 2024-08-09. MRN 1419471. / Ms. Hernandez is a 56-year-old woman. Known **Christmas**', followed by the specialist clinic since 2017. / Follow-up in 4 weeks … (removed as HOSPITAL)

**Condition removed in a free-form note** (4 in all)

- `nat-18` … Edwards (social work), palliative care, chaplain. Karyotype confirms **Edwards**. Parents asked for comfort-focused care and time at home if possible. (removed as HCW)
- `nat-24` … for fever, injection kit if vomiting. She wears a bracelet that says **ADDISON**. Partner Kim can give the injection. (removed as HCW)

**Condition removed in a note that also names the patient** (8 in all)

- `eb-0466` … 9149053. / The patient is a 73-year-old woman. Ms. Baker asked whether **Baker** was the cause of her symptoms. / Sleep has improved. Eating and drinkin… (removed as PATIENT)
- `eb-0537` …33. / 74-year-old woman, seen for review. Patient: Edwards, Elena. PMH: **Edwards**, hypothyroidism. / No new allergies. Chest clear, abdomen soft and non-… (removed as HCW)

**Condition removed where only the next sentence decides** (18 in all)

- `eb-0172` …ord 9715649. / 83-year-old man, seen for review. Discussed at handover: **Barrett**. It was first diagnosed in 2005 and the treatment has not changed. / BP… (removed as HCW)

**Name left visible despite a clear name cue** (1 in all)

- `eb-1276` …, 2023-08-01. Record 5152365. / The patient is a 33-year-old woman. Ms. **Fabry** presents with a new rash. / Follow-up in 6 weeks or sooner if symptoms …

**Name left visible in a free-form note** (7 in all)

- `nat-20` Derm: new plaques on arms + neck, bx taken. Will phone **Sweet** with the result, best number is the mobile. Pred 40 in the meantime.

**Name left visible in a note that also names the condition** (1 in all)

- `eb-1473` …3-06-22. Record 5124170. / The patient is a 35-year-old woman. Patient: **Crohn**, Beatriz. PMH: Crohn, gout. / Weight is stable since the last visit. Pa…

**Name left visible where only the next sentence decides** (63 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## RoBERTa i2b2

100 failures in all.


**Condition removed although the sentence says it is a disease** (9 in all)

- `eb-0004` … note, 2023-01-27. MRN 7849584. / Mr. Ryan is an 81-year-old man. Known **Graves**', followed by the specialist clinic since 2019. / Routine bloods are un… (removed as U-PATIENT)
- `eb-0145` …-23. MRN 6712477. / Reviewed Mr. Rojas, a 33-year-old man. Impression: ?**Barrett**. Bloods sent. / Sleep has improved. No new allergies. / Reviewed with Dr.… (removed as U-STAFF)

**Condition removed in a free-form note** (6 in all)

- `nat-09` …stable, hearing aids both sides. Mom says he is more tired this week. **Hunter** clinic at the children's hospital wants a repeat echo before the next… (removed as U-HOSP)
- `nat-14` Ruptured **Baker** can look just like a DVT, so we scanned the leg first. No clot. Expla… (removed as U-PATIENT)

**Condition removed in a note that also names the patient** (15 in all)

- `eb-0034` … 6445498. / The patient is an 81-year-old man. Mr. Graves asked whether **Graves** was the cause of his symptoms. / Sleep has improved. BP 115/67, pulse 6… (removed as U-PATIENT)
- `eb-0177` … 9481189. / The patient is a 31-year-old man. Mr. Barrett asked whether **Barrett** was the cause of his symptoms. / Current medication list reviewed and u… (removed as U-PATIENT)

**Condition removed where only the next sentence decides** (47 in all)

- `eb-0019` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Is it inherited, and should the children be tested? / Chest clear, abd… (removed as U-PATIENT)
- `eb-0166` …6826. / 55-year-old woman, seen for review. The next question was about **Barrett**. Is it inherited, and should the children be tested? / Safety-net advic… (removed as U-PATIENT)

**Name left visible in a free-form note** (2 in all)

- `nat-13` ortho f/u. **baker** here for R knee, swelling x 3 wks, worse w stairs. no calf pain, d-di…

**Name left visible where only the next sentence decides** (21 in all)

- `eb-0597` …022-12-11. Record 8992255. / 52-year-old man, seen for review. Briefly, **Sweet**. He was pleasant and answered every question. / BP 113/72, pulse 89, af…

## OpenAI Privacy Filter

159 failures in all.


**Condition removed although the sentence says it is a disease** (17 in all)

- `eb-0144` …lix Williamson, 66, attends for review. Family history is notable for **Barrett** esophagus in a first-degree relative. / Imaging was requested and is bo… (removed as S-private_person)
- `eb-0436` … 7141217. / Deepa Caldwell, 31, attends for review. Older notes mention **Baker** cyst, although the original report is not available. / Sleep has improv… (removed as B-private_person)

**Condition removed in a free-form note** (6 in all)

- `nat-08` Surveillance list, GI: 11 pts due this quarter. 7 **Barrett**, 3 post-polypectomy, 1 FAP. Two declined. (removed as S-private_person)
- `nat-14` Ruptured **Baker** can look just like a DVT, so we scanned the leg first. No clot. Expla… (removed as E-private_person)

**Condition removed in a note that also names the patient** (25 in all)

- `eb-0177` … 9481189. / The patient is a 31-year-old man. Mr. Barrett asked whether **Barrett** was the cause of his symptoms. / Current medication list reviewed and u… (removed as S-private_person)

**Condition removed where only the next sentence decides** (56 in all)

- `eb-0031` …ounter 2023-06-25. MRN 2862205. / The patient is a 40-year-old man. Re: **Graves**. It was added to the problem list in error. Please remove it. / Imaging… (removed as S-private_person)

**Name left visible despite a clear name cue** (5 in all)

- `eb-0586` …2-08-22. Record 9135145. / 24-year-old man, seen for review. Called Mr. **Sweet** at home; no answer, message left. / Current medication list reviewed an…

**Name left visible in a free-form note** (13 in all)

- `nat-02` …han gestational thyrotoxicosis. Start PTU, recheck in 2 wks. Spoke w/ **Graves** from OB who will arrange growth scans.

**Name left visible in a note that also names the condition** (6 in all)

- `eb-0609` …e 2022-07-23. MRN 8119027. / 49-year-old man, seen for review. Patient: **Sweet**, Felix. PMH: Sweet, migraine. / Weight is stable since the last visit. …

**Name left visible where only the next sentence decides** (31 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## Qwen3-4B, prompted

160 failures in all.


**Condition removed although the sentence says it is a disease** (7 in all)

- `eb-0004` … note, 2023-01-27. MRN 7849584. / Mr. Ryan is an 81-year-old man. Known **Graves**', followed by the specialist clinic since 2019. / Routine bloods are un… (removed as NAME)
- `eb-0149` …ter 2023-06-03. MRN 3744855. / Mr. Chambers is a 41-year-old man. Known **Barrett**'s, followed by the specialist clinic since 2006. / Vaccinations are up … (removed as NAME)

**Condition removed in a free-form note** (1 in all)

- `nat-33` …ce childhood, angiokeratomas on trunk. a-Gal A undetectable. So it is **Fabry**, and his brother needs testing too. ERT referral sent. (removed as NAME)

**Condition removed in a note that also names the patient** (18 in all)

- `eb-0034` … 6445498. / The patient is an 81-year-old man. Mr. Graves asked whether **Graves** was the cause of his symptoms. / Sleep has improved. BP 115/67, pulse 6… (removed as NAME)
- `eb-0177` … 9481189. / The patient is a 31-year-old man. Mr. Barrett asked whether **Barrett** was the cause of his symptoms. / Current medication list reviewed and u… (removed as NAME)

**Condition removed where only the next sentence decides** (9 in all)

- `eb-0382` …9-04. MRN 4326710. / 65-year-old man, seen for review. Team asked about **Hunter** again. It could explain these findings, but other causes are more lik… (removed as NAME)

**Name left visible despite a clear name cue** (21 in all)

- `eb-0010` …-21. Record 1755654. / The patient is an 84-year-old man. PATIENT NAME: **GRAVES**, GEORGE / Weight is stable since the last visit. Pain is controlled wit…

**Name left visible in a free-form note** (13 in all)

- `nat-02` …han gestational thyrotoxicosis. Start PTU, recheck in 2 wks. Spoke w/ **Graves** from OB who will arrange growth scans.

**Name left visible in a note that also names the condition** (12 in all)

- `eb-0033` …e 2024-04-03. MRN 1992853. / The patient is a 35-year-old man. Patient: **Graves**, David. PMH: Graves, hypertension. / Chest clear, abdomen soft and non-…

**Name left visible where only the next sentence decides** (79 in all)

- `eb-0018` …2694. / 31-year-old woman, seen for review. The next question was about **Graves**. Can she go home with her sister on Friday? / Chest clear, abdomen soft…

## Small encoder, fine-tuned

18 failures in all.


**Condition removed in a free-form note** (9 in all)

- `nat-00` 54F w/ hx **graves** s/p RAI 2016, now on levothyroxine 112 mcg. TSH 2.1 last month. No tr… (removed as NAME)
- `nat-09` …stable, hearing aids both sides. Mom says he is more tired this week. **Hunter** clinic at the children's hospital wants a repeat echo before the next… (removed as NAME)
- `nat-18` … Edwards (social work), palliative care, chaplain. Karyotype confirms **Edwards**. Parents asked for comfort-focused care and time at home if possible. (removed as NAME)
- `nat-24` … for fever, injection kit if vomiting. She wears a bracelet that says **ADDISON**. Partner Kim can give the injection. (removed as NAME)

**Condition removed in a note that also names the patient** (6 in all)

- `eb-0178` …88794. / 67-year-old man, seen for review. Patient: Barrett, Kofi. PMH: **Barrett**, gout. / Repeat bloods in 5 weeks. Vaccinations are up to date. / Santiag… (removed as NAME)
- `eb-0465` …9867. / 74-year-old woman, seen for review. Patient: Baker, Amara. PMH: **Baker**, type 2 diabetes. / Imaging was requested and is booked for next month.… (removed as NAME)
- `eb-0862` …69. / 34-year-old man, seen for review. Patient: Huntington, Ivan. PMH: **Huntington**, osteoarthritis. / Weight is stable since the last visit. Routine blood… (removed as NAME)

**Name left visible despite a clear name cue** (1 in all)

- `eb-0514` …28. Record 2281828. / 68-year-old woman, seen for review. PATIENT NAME: **EDWARDS**, OLIVIA / Vaccinations are up to date. BP 146/77, pulse 64, afebrile. / S…

**Name left visible in a free-form note** (2 in all)

- `nat-10` 6 yo boy for infusion #41, here with mom. **Hunter** family has moved, new number in the chart. Mom says he is more tired …
- `nat-34` Nephro: proteinuria 1.1 g, unchanged. **Fabry** would rather not have a biopsy yet. Repeat ACR in 3 mo, on max ACEi.

## Qwen3-4B, QLoRA

38 failures in all.


**Condition removed although the sentence says it is a disease** (12 in all)

- `eb-0000` …4-05-04. Record 9464858. / Mr. Frazier is a 29-year-old man. DIAGNOSIS: **GRAVES** DISEASE / Routine bloods are unremarkable. Eating and drinking normally… (removed as NAME)
- `eb-0433` …-11-21. MRN 9993308. / Olivia Mejia, 43, attends for review. DIAGNOSIS: **BAKER**'S CYST / Routine bloods are unremarkable. Weight is stable since the la… (removed as NAME)
- `eb-0576` …. MRN 7483037. / Reviewed Ms. Chavez, a 72-year-old woman. Impression: ?**Sweet**. Bloods sent. / Safety-net advice given. No new allergies. / Reviewed wit… (removed as NAME)
- `eb-0828` …7. MRN 7534316. / Reviewed Mr. Henderson, a 45-year-old man. DIAGNOSIS: **HUNTINGTON** DISEASE / Chest clear, abdomen soft and non-tender. Weight is stable si… (removed as NAME)

**Condition removed in a free-form note** (2 in all)

- `nat-09` …stable, hearing aids both sides. Mom says he is more tired this week. **Hunter** clinic at the children's hospital wants a repeat echo before the next… (removed as NAME)
- `nat-24` … for fever, injection kit if vomiting. She wears a bracelet that says **ADDISON**. Partner Kim can give the injection. (removed as NAME)

**Condition removed in a note that also names the patient** (23 in all)

- `eb-0033` …92853. / The patient is a 35-year-old man. Patient: Graves, David. PMH: **Graves**, hypertension. / Chest clear, abdomen soft and non-tender. BP 121/65, p… (removed as NAME)
- `eb-0178` …88794. / 67-year-old man, seen for review. Patient: Barrett, Kofi. PMH: **Barrett**, gout. / Repeat bloods in 5 weeks. Vaccinations are up to date. / Santiag… (removed as NAME)
- `eb-0393` …d 9190680. / 53-year-old man, seen for review. Mr. Hunter asked whether **Hunter** was the cause of his symptoms. / Repeat bloods in 4 weeks. Follow-up in… (removed as NAME)

**Condition removed where only the next sentence decides** (1 in all)

- `eb-0163` …2023-11-07. MRN 6058010. / 87-year-old woman, seen for review. Briefly, **Barrett**. It is the likeliest diagnosis, and treatment can start now. / Pain is … (removed as NAME)
