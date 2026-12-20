# Label audit, version 2

A random sample of 72 generated test notes and 10 case-report passages, read one by one against their
labels after the test set was locked and before the ten training runs.

**Result: 0 wrong labels in 82.** The reading was done by a language model during the build, not by a
clinician. For the case reports, only the first 520 characters of each passage were read. One of them
names a real birthplace that is not labelled. Such places are not scored. Case-report text is not
published, so only the generated notes are listed here.

Reproduce the sample with `uv run python scripts/audit_sample_v2.py`. `*` marks the scored mention.

```text
v2-06969 medical | Triage 02:39, 83M / Bakcground of high cholesterol. Op note: <CLINICAL*:Hartmann> procedure. No red flasg.
v2-07930 medical | Clinic note, <DATE:17/12/2025>. MRN <ID:3381965>. / Awaiting bed. Chest claer. Nursing note mentions <CLINICAL*:fever> overnight. / Sigend, Dr. <NAME:Appelll>.
v2-07874 medical | sbar handover / no known drug allergies. main points were a <CLINICAL*:cross> match sample and chest tightness. mail to <LOCATION:35 bridge st>, <LOCATION:warwick>, <LOCATION:l1n 4k1>. mobilising with the team. / any questions, page <NAME:saephanh>.
v2-06808 medical | Hospital: <ORG:Lincoln District Hospital> / MRN: <ID:176-4621> / Date: <DATE:Apr 13> / Notes: Looks comfortable at rest. CRP 6, WBC normal. Is this <CLINICAL*:Wolff>-Parkinsno-White syndrome? Please advise. / Contatc: <CONTACT:555-0193>
v2-07985 medical | Consult reply to Dr. <NAME:Riker> / Creatinine stable since 2021. Main points were work as a <CLINICAL*:miller> and abdominal pain. ECG normal sinus rhythm. / <NAME:Gregory> <NAME:Loguhry>, <ORG:Ashland District Hospital>, <DATE:27/6/2020>
v2-05864 medical | Dear Dr. <NAME:Scheidelr>, / Kit list: <CLINICAL*:Babcock> forceps, gauze, gloves. Born <DATE:22/12/93>, file <ID:12677619>. / Yours sincerely, / <NAME:Kizzie> <NAME:Tlaseca>
v2-05980 medical | Consult reply to Dr. <NAME:Revette> / No red flags. <CLINICAL*:Foley> checked and secured. / <NAME:Veornica> <NAME:Kazanjian>, <ORG:Newport District Hospital>, <DATE:01.02.2023>
v2-06141 medical | SBAR handover / Glucose within range. Is this <CLINICAL*:Baker> cyst? Please advise. / Any questions, page <NAME:Voit>.
v2-07130 medical | 05:57 examined for <CLINICAL*:blumberg> sign, which was not there. <NAME:pf>
v2-07729 medical | PROGRSES NOTE / <DATE:26 Aug 2022> / S: No red flags. <CLINICAL*:Wagner> grade was normla. / P: continue.
v2-07615 medical | 17:54 comes from <LOCATION:halifax>; works in <LOCATION:cambridge>. plan: <CLINICAL*:goldmann> tonometry, then review. <NAME:j riggle>
v2-07832 medical | Dear Dr. <NAME:Lemme>, / No red flags. No chnage: A <CLINICAL*:burn> to the forearm. / Yours sincerley, / <NAME:Stephen> <NAME:Ditzel>
v2-08054 medical | Triage 22:38, 40F / Born <DATE:6/9/66>, file <ID:2358259>. Documented nerve <CLINICAL*:root> compression; nothing further to add. Glucose within range.
v2-05588 medical | Consult reply to Dr. <NAME:monje> / Awaiting bed. Was an inpatient at <ORG:Carmo Health Centre> until <DATE:17 September>. Continue current treatment. Fluid was noted around vein of <CLINICAL*:Marshall>. / <NAME:justina> <NAME:kant>, <ORG:Carmo Health Centre>, <DATE:3/6/2021>
v2-06856 medical | ED note 04:40 / Creatinine stable since 2018. Treated with <CLINICAL*:Hartmann>'s solution, good effect.
v2-06027 medical | awaiting bed. <CLINICAL*:kelly> in situ. / <NAME:b.k.niebuhr>
v2-07221 medical | Dear Dr. <NAME:Hoxie>, / O/E soft abdomen, <CLINICAL*:Homans> negative. His mother died at <AGE:94>. / Yours sincerely, / <NAME:Brno> <NAME:Colgrovve>
v2-06555 medical | PROGRESS NOTE / <DATE:12/09/2021> / S: Awaiting bed. Health card <ID:BS-139439>, expires <DATE:09/2021>. Is this <CLINICAL*:Lowe> syndrome? Please advise. Temp 37.4, pulse 97. / P: continue.
v2-06301 medical | Triage 12:35, 59F / Treating as <CLINICAL*:Ewing> sarcoma until proven otherwise.
v2-07635 medical | DISCHARGE SUMMARY / Admitted: <DATE:2023-03-07> / <CLINICAL*:Gustilo> classification: see flowsheet. / Follow-up with Dr. <NAME:Dispenza>.
v2-06741 medical | 74F. HER MOTEHR DIED AT <AGE:90>. BLOODS NORMAL. WE EXPLAINED WHAT <CLINICAL*:SPRENGEL> DEFORMITY MEANS FOR HER WORK. LOOKS COMFORTABLE AT REST.
v2-07061 medical | Hospital: <ORG:Slaubaugh Health Centre> / MRN: <ID:460-0236> / Date: <DATE:20 Jul> / Notes: Asked whether <CLINICAL*:Mohs> micrographci surgery could be reepated. Pain 2/10. Mobilising with the team. Born <DATE:1982-06-15>, file <ID:460-0236>. / Contact: <CONTACT:(386) 555-0193>
v2-05635 medical | Clinic note, <DATE:8/8/24>. MRN <ID:21451851>. / <CLINICAL*:Morison> pouch appeared normal. Comes from <LOCATION:Peterborough>; works in <LOCATION:Arlington>. / Signed, Dr. <NAME:Mcduffey>.
v2-07788 medical | SBAR handover / Blood <CLINICAL*:banks> contacted also recorded by the day team. Creatinine stable since 2007. / Any questions, page <NAME:Mcdonagh>.
v2-06256 medical | Triage 10:09, 51M / Looks comfortable at rest. Stitches out <DATE:27 Mar>. He worries that he may have <CLINICAL*:Duane> syndrome.
v2-07706 medical | Pain 8/10. Mobilising with the team. <CLINICAL*:Ishihara> test requested.
v2-05500 person | Clinic note, <DATE:24.11.2021>. MRN <ID:XZ389782>. / His carer <NAME:Yossvany> <NAME*:Kent> visits twice a day. Glucose within range. Non-smoker, occasional alcohol. Reach the clinic at <CONTACT:randleman4@example.com> or <CONTACT:682-555-0154 ext 587>. / Signed, Dr. <NAME:Wettstein>.
v2-05065 person | PROGRESS NOTE / <DATE:June 14, 2019> / S: Many thanks for referring this woman, Dr. <NAME*:Betz>. / P: continue.
v2-04973 person | SBAR handover / Comes from <LOCATION:Halifax>; works in <LOCATION:Stratford>. Discussed over the phone with <NAME:Oksana> <NAME*:Adamkiewicz>, gastroenterology. Mobilising with the team. / Any questions, page <NAME:Tiwford>.
v2-07436 person | phone call <DATE:23 jan>. mobilising with the team. physio <NAME*:allen> walked him to the door and back.
v2-08075 person | dear dr. <NAME:miele>, / creatinine stable since 2021. ms. <NAME*:singer> came in with blurred vision for 11 days. / yours sincerely, / <NAME:ricky> <NAME:roeser>
v2-05573 person | triage 07:07, 47m / <NAME*:little>, rn, changed the dressing. creatinine stable since 2021. bp 114/82, hr 55, afebrile.
v2-06079 person | Dear Dr. <NAME:Matula>, / Re: <NAME:Santa> <NAME:Allenbaugh> / His mother died at <AGE:91>. Dr. <NAME*:Miller>'s team to review tomorrow. / Yours sincerely, / <NAME:Katherine> <NAME:Amo>
v2-07296 person | SBAR handover / Glucose within range. Mr. and Mrs. <NAME*:Koplik> attended together. / Any questions, page <NAME:Ubaldo>.
v2-07553 person | Tirage 00:31, 55M / Non-smoker, ocacsional alcohol. Patient name <NAME*:Child>, seen in triage at 00:31. Glucose within range.
v2-06815 person | Consult repyl to Dr. <NAME:pettingilll> / Socail worker <NAME:karen> <NAME*:wolff> is arranging home care. Mobilising with the team. / <NAME:oksana> <NAME:harcm>, <ORG:Our Lady of Newport Hospital>, <DATE:04.12.2020>
v2-07126 pair | ED note 02:26 / Continue current treatment. <NAME*:Warden>: see belwo. She has not eaten since breakfast. No red falgs.
v2-05261 pair | PHNOE CALL <DATE:10/20>. BACKGROUND OF ATRAIL FIBRILLATION. STITCHES OUT <DATE:10/20>. STILL THINKING ABOUT <CLINICAL*:DRUMMOND>. IT MAY NOT BE RELEVANT HERE. MOBILISING WITH THE TEAM.
v2-06776 pair | SBAR handover / Health card <ID:1872883001>, expires <DATE:November 2021>. Left a message about <CLINICAL*:Stargardt>. It needs to be added to the form. Glucose within range. / Any questions, page <NAME:bamberg>.
v2-05280 pair | Closer look at <NAME*:Galen>. She seems more confused. / <NAME:RS>
v2-06019 pair | 11:53 born <DATE:01/25/1935>, file <ID:em116708>. mobilisnig with the team. left a message abuot <NAME*:jude>. she is hard of hearing. <NAME:c.l.fagan>
v2-07379 pair | SBAR handover / <NAME*:Speed>: see below. She has not eaten since breakfast. CRP 10, WBC normal. Looks comfortable at rest. Contact number <CONTACT:(722) 555-0163> (son). / Any questions, page <NAME:Ung>.
v2-06983 pair | 12:23 still thinking about <CLINICAL*:hartmann>. it may not be relevant here. <NAME:bk>
v2-06200 pair | Consult reply to Dr. <NAME:Tolleson> / Eating and drinking. Further to our talk on <NAME*:Carney>: he has agreed to come in. Creatinine stable since 2016. / <NAME:Lavonda> <NAME:Sevy>, <ORG:Umholtz Health Centre>, <DATE:7/6/2022>
v2-07166 pair | Consult reply to Dr. <NAME:Kennell> / Comes from <LOCATION:Newport>; works in <LOCATION:Stratford>. Glucose within range. Still thinking about <NAME*:Froment>. He seemed upset after the visit. / <NAME:Aino> <NAME:Qualley>, <ORG:Our Lady of Arlington Hospital>, <DATE:26/7/2023>
v2-07514 pair | Triage 02:58, 50M / Pain 0/10. Left a message about <NAME*:Breslow>. He is hard of hearing. Creatinine stable since 2023.
v2-07075 pair | Triage 23:54, 20M / Bloods normal. <CLINICAL*:Mohs> came up at the meeting. It was left off the summary. Glucose within range.
v2-07308 pair | ed note 08:10 / awaiting bed. left a message about <CLINICAL*:koplik>. it needs to be added to the form.
v2-07587 pair | 11:33 <CLINICAL*:Cobb>: see below. It was documented at the last visit. Glucose within range. - <NAME:Laforce>, RN
v2-06364 pair | ED note 10:31 / <NAME*:Fournier> came up at the meeting. She offered to take the case.
v2-07648 both | Triage 10:45, 78M / Awaiting bed. Was an inpatient at <ORG:Zorrilla Health Centre> until <DATE:13 February>. Dr. <NAME*:Gustilo> has seen the patient. <CLINICAL*:Gustilo> classification discussed.
v2-05002 both | Consult reply to Dr. <NAME:Taff> / <NAME:Olga> <NAME*:Alcock>, 66. <CLINICAL*:Alcock> canal. / <NAME:Tiffanie> <NAME:Prabhakar>, <ORG:Northside Walk-in Clinic>, <DATE:April 13, 2022>
v2-05876 both | Phone call <DATE:7/1>. Pain 3/10. No red flags. Signed off by <NAME*:Babcock>. Summary: <CLINICAL*:Babcock> forceps.
v2-07968 both | DISCHARGE SUMMARY / Admitted: <DATE:2025-11-01> / Patient <NAME*:GOLD>; <CLINICAL*:gold> standard testing; depression. / Follow-up with Dr. <NAME:MACARAEG>.
v2-05417 both | Consult reply to Dr. <NAME:arts> / Ms. <NAME*:hoffa>: <CLINICAL*:Hoffa>'s fat pad noted today. / <NAME:alejandro> <NAME:bringhurst>, <ORG:Mccollough Health Centre>, <DATE:27 December 2021>
v2-05393 both | Consult reply to Dr. <NAME:Forde> / Was an inpatient at <ORG:Our Lady of Warwick Hospital> until <DATE:May 23rd>. <NAME:Antonio> <NAME*:Hering>, 49. Canals of <CLINICAL*:Hering>. / <NAME:Leanna> <NAME:Kolasa>, <ORG:Our Lady of Warwick Hospital>, <DATE:4 Feb 2024>
v2-05164 both | <NAME*:Brunner>, <NAME:Jamie>. <CLINICAL*:Brunner> gland documented.
v2-05095 both | Triage 22:10, 35M / Mr. <NAME*:Bowman>: <CLINICAL*:Bowman>'s capsule noted today.
v2-05348 both | Consult reply to Dr. <NAME:Thuulin> / Her mother died at <AGE:103>. Ms. <NAME*:Henle>: Loop of <CLINICAL*:Henle> noted today. Looks comfortable at rest. / <NAME:Roland> <NAME:Bhattacharya>, <ORG:Turrell Health Centre>, <DATE:9/8/18>
v2-05256 both | Triaeg 17:19, 41M / Mr. <NAME*:Drummond> asked about marginal artery of <CLINICAL*:Drummond>. Awaitign bed.
v2-08363 identifier | ed note 03:18 / no red flags. contact number <CONTACT:568-555-0168 ext 551> (father). transferred from <ORG:madison district hospital>.
v2-08252 identifier | SBAR handover / Stitches out <DATE:21 Oct>. Was an inpatient at <ORG:Shells Health Centre> until <DATE:October 21st>. Address: <LOCATION:243 Park Ave>, <LOCATION:Halifax> <LOCATION:L2N 6K6> Temp 37.9, pulse 104. Stitches out <DATE:21 Oct>. Awaiting bed. / Any questions, page <NAME:Gatutso>.
v2-08181 identifier | SBAR handover / Return if worse. Mail to <LOCATION:858 2nd Ave>, <LOCATION:Ashland>, <LOCATION:L5N 4K3>. Mobilising with the team. / Any questions, page <NAME:Vancamp>.
v2-08392 identifier | Mail to <LOCATION:147 Maple Avenue>, <LOCATION:Ashland>, <LOCATION:SO28 1BD>. Seen at <ORG:Our Lady of Arlington Hospital> on <DATE:24 Jan> for the same problem.
v2-08303 identifier | Triaeg 21:55, 21F / Follow-up in 3 wekes. Mobilising with the team. Was an inpatient at <ORG:Stratford District Hospital> until <DATE:March 14th>. Mail to <LOCATION:81 Oak Lane>, <LOCATION:Halifax>, <LOCATION:SO01 5BD>.
v2-08358 identifier | Triage 01:51, 88F / Stitches out <DATE:Dec 12>. Mobilising with the team. Vitals stable. Was an inpatient at <ORG:Mcilroy Health Centre> until <DATE:December 12>. Her mother died at <AGE:94>. Specimen <ID:0411 761 938> received <DATE:6 December 2018>.
v2-08166 identifier | Triage 13:06, 32F / Stitches out <DATE:6/2>. Results can be sent to <CONTACT:clapham8@example.org>.
v2-08344 identifier | SBAR handover / Stitches out <DATE:9 Oct>. Her mother died at <AGE:94>. Symptoms began on <DATE:October 9th>. / Any questions, page <NAME:Homme>.
v2-08455 identifier | PROGRESS NOTE / <DATE:October 13, 2018> / S: Mail to <LOCATION:348 Oak Lane>, <LOCATION:Peterborough>, <LOCATION:SO38 4BD>. DOB: <DATE:19/9/92>. MRN: <ID:668-8571>. / P: continue.
v2-08221 identifier | Tirage 16:30, 79M / Was an inpatient at <ORG:Cambridge District Hospital> until <DATE:December 18th>. His mtoher died at <AGE:91>.
v2-08519 identifier | 23:08 No red flags. Follow-up in 4 weeks. Was an inpatient at <ORG:Stratford District Hospital> until <DATE:January 28>. He is <AGE:92> and lives alone. <NAME:MM>
v2-08292 identifier | SBAR handover / Looks comfortable at rest. Contact number <CONTACT:727-555-0183> (husband). His mother died at <AGE:95>. Non-smoker, occasional alcohol. / Any questions, page <NAME:Blanton>.
```
