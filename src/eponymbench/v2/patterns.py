"""Sentence patterns for version 2. Lines starting with * are held out: only the test set uses them.

{E}  the target surname, used for a person             -> NAME
{P}  a phrase holding the target, as a medical term     -> the target word is CLINICAL
{C}  the bare target word, as a medical term            -> CLINICAL
{first} {last} {doc} {dfirst} {nfirst} {sig}  others    -> NAME
{date} {shortdate} {monthyear} {dob}                    -> DATE
{phone} {fax} {email} -> CONTACT   {mrn} {idnum} -> ID   {street} {town} {zip} -> LOCATION
{hosp} -> ORG   {age90} -> AGE
Every other slot is plain text. A leading @ marks patterns where the target is the patient.
"""


def bank(text):
    """Return (training patterns, held-out patterns)."""
    lines = [line.strip() for line in text.strip().splitlines()]
    return [s for s in lines if s[0] != "*"], [s[1:].strip() for s in lines if s[0] == "*"]


PERSON = bank("""
@{title} {E} came in with {sx} for {n} days.
@{title} {E} is doing well after {his} procedure.
@Saw {title} {E} again today for {sx}.
@{E}, {first}: {age} y, {sx}.
@Pt {E} reports {sx}, worse at night.
@Patient name {E}, seen in triage at {time}.
@{first} {E} is a {age}-year-old {man} with {dx}.
@{title} {E}'s {relative} drove {him} in.
@{title} {E} denies {sx}.
@Transferred {E} from the ward at {time}.
@{E} settled overnight and slept well.
@Reviewed with {title} {E} and {his} {relative}; both agree.
@{title} {E} declined the flu shot.
@{title} {E} would like results by phone.
@I had the pleasure of meeting {title} {E} in clinic.
@{title} {E} has been taking {his} tablets as prescribed.
@PT: {E}
@Name: {first} {E}
@{title} {E} fell at home this morning.
@Please book {title} {E} for repeat bloods.
@{title} {E} left before being seen.
@{title} {E} remains under our care for {dx}.
@Admitting {title} {E} for observation.
@Spoke to {E} about smoking; {he} is not ready to stop.
Case discussed with Dr {E} in cardiology.
Dr. {E} will follow up on the culture.
Seen by Dr. {E} this morning, no changes.
Dr. {E} (surgery) advises conservative management.
Consult requested from Dr. {dfirst} {E}.
Referring physician: {E}, {dfirst}.
Reporting physician: {E}
Attending: {E}
On-call registrar {E} informed at {time}.
Anesthetist Dr {E} aware.
Plan agreed with Prof. {E}.
Dr. {E}'s team to review tomorrow.
Operation performed by Mr. {E} without complication.
Assisted by {E} and {last}.
Physio {E} walked {him} to the door and back.
{E}, RN, changed the dressing.
Medication checked by {E} and {last}.
Family doctor is Dr. {E}.
Records requested from Dr. {E}'s office.
Dr {E} from neurology rang back.
Sister {E} took the call.
Pharmacist {dfirst} {E} reviewed the chart.
Social worker {nfirst} {E} is arranging home care.
{His} neighbour, {nfirst} {E}, has the keys.
{His} {relative} {nfirst} {E} can be reached after work.
Emergency contact: {nfirst} {E} ({relative}).
Accompanied by {his} {relative}, {title2} {E}.
Interpreter: {nfirst} {E}.
Dictated by {E}.
Verified by {dfirst} {E}, MD.
Thank you, {E}
Copy to: Dr. {E}
Handed over to {E} at {time}.
Letter from Dr. {E} scanned to the chart.
*@{title} {E} walked in complaining of {sx}.
*@Re: {first} {E}
*@Surname: {E}. Given name: {first}.
*@Contacted {E} with the results; {he} will come back if things get worse.
*@{title} {E} is keen to go home.
*@Bed {bed}: {E}. Comfortable.
*@I reviewed this pleasant {age}-year-old {man}, {title} {E}.
*@{title} and Mrs. {E} attended together.
*Neurosurgeon on duty ({E}) has seen the images.
*Dr. {E} to see before discharge.
*Discussed over the phone with {dfirst} {E}, gastroenterology.
*Bloods taken by {E} at {time}.
*Author: {dfirst} {E}, NP
*Dr {E} happy with plan.
*{His} carer {nfirst} {E} visits twice a day.
*Witnessed by {nfirst} {E}.
*As per Dr. {E}, stop the infusion.
*{E} / {last} on nights.
*Many thanks for referring this {man}, Dr. {E}.
""")

DISEASE = bank("""
Past history includes {P}.
{P} diagnosed {n} years ago.
Background: {dx}, {P}.
Under follow-up for {P}.
{P} remains well controlled.
Findings are in keeping with {P}.
Differential includes {P} and {dx}.
{His} {relative} has {P}.
Treated elsewhere for {P} in {year}.
Workup for {P} was negative.
Known case of {P}.
{P} cannot be excluded at this stage.
We explained what {P} means for {his} work.
Started treatment for {P} last month.
Comorbidities: {P}, {dx}, {dx2}.
Biopsy consistent with {P}.
Low suspicion for {P}.
{P}, ongoing.
Screening for {P} was offered to the family.
Admitted with a flare of {P}.
*Hx {P}.
*Coding: {P}; {dx}.
*{He} worries that {he} may have {P}.
*Treating as {P} until proven otherwise.
*Nothing on imaging to support {P}.
*Longstanding {P}, no recent admissions.
*Is this {P}? Please advise.
""")

SIGN = bank("""
{P} negative.
{P} positive on the right.
No {P}.
{P} was absent bilaterally.
On examination, {P} was present.
Examination: {P} neg, abdomen soft.
{P} equivocal today.
{P} could not be assessed because of pain.
{P} seen, as in the last note.
Looked for {P}; none found.
Neuro: {P} not elicited.
{P} pos.
Abdomen tender, {P} negative, bowel sounds normal.
{C} neg.
{C} negative, no guarding.
{C} positive.
Clinical signs: {C} -, rebound -.
*Examined for {P}, which was not there.
*{P} (-), reflexes brisk.
*{P} now resolved.
*O/E soft abdomen, {C} negative.
*{C} +ve on the left, -ve on the right.
*There was {P} on inspection.
""")

TEST = bank("""
{P} was normal.
{P} requested.
{P} on admission as charted.
{P} repeated today, unchanged.
Awaiting {P}.
{P} done in clinic.
Results of {P} are in the chart.
{P} recorded at {time}.
We used {P} to guide the decision.
{P} unremarkable.
Plan: {P}, then review.
{P} abnormal, see report.
{C} normal.
{C} booked for next week.
*{P}: see flowsheet.
*Could we have {P} before clinic, please?
*Based on {P}, low risk.
*{C} result pending.
*Last {P} was in {year}.
""")

PROCEDURE = bank("""
Previous {P} in {year}.
Underwent {P} without complication.
Consented for {P}.
Day {n} after {P}.
{P} was discussed as an option.
Listed for {P} next month.
Recovering well from {P}.
{P} was performed under general anesthesia.
The surgeon proceeded with {P}.
Scar from {P} is well healed.
Surgical history: {P}, appendectomy.
Not a candidate for {P}.
S/p {P}.
*{P} went smoothly, blood loss minimal.
*Had {P} abroad {n} years ago.
*Asked whether {P} could be repeated.
*Op note: {P}.
*Symptoms returned {n} months after {P}.
""")

DEVICE = bank("""
{P} in place.
{P} inserted at {time}.
{P} removed this morning without difficulty.
{P} replaced today.
Changed {P}, good position.
{P} was used during the procedure.
Plan to remove {P} tomorrow.
{P} draining clear fluid.
No issues with {P}.
{P} working well.
Site of {P} clean and dry.
{P} not available, alternative used.
{C} in situ.
{C} out this morning.
*{P} still needed, review daily.
*Trouble passing {P}, second attempt successful.
*Kit list: {P}, gauze, gloves.
*{C} checked and secured.
*Went home with {P}.
""")

DRUG = bank("""
{P} given at {time}.
Started {P}.
Treated with {P}, good effect.
{P} applied as directed.
Tolerated {P} well.
{P} stopped after {n} days.
Irrigated with {P}.
Received {P} in the emergency department.
{P} on the chart, not yet given.
*Switched to {P} after the first dose.
*No reaction to {P}.
*{P} x1, then reassess.
""")

# anatomy is never trained on, so all of its patterns are held out
ANATOMY = bank("""
*{P} appeared normal.
*Imaging shows normal {P}.
*The mass lies close to {P}.
*{P} was identified and preserved.
*Dissection continued to the level of {P}.
*Tenderness over {P}.
*Small lesion near {P}.
*No abnormality of {P}.
*{P} well seen on MRI.
*Fluid was noted around {P}.
*The incision was extended through {P}.
*Biopsy taken from {P}.
""")

WORD = bank("""
{P} noted.
Reports {P}.
Comments: {P}.
{P} since last week.
Asked about {P}.
Nursing note mentions {P}.
No change: {P}.
{P} on review.
Triage: {P}.
History of {P}.
Main points were {P} and {sx}.
We talked about {P}.
*{He} mentions {P}.
*{P}, otherwise well.
*Overnight: {P}.
*Documented {P}; nothing further to add.
*{P} also recorded by the day team.
""")

# (shared lead, person reading, medical reading). Both halves of a pair share the lead, so only the
# next sentence says what the word means.
PAIRS = {
    "any": bank("""
Waiting on {X}. | {He} said {he} would ring back. | It should be done by tomorrow.
{X}: see below. | {He} has not eaten since breakfast. | It was documented at the last visit.
Quick question about {X}. | Does {he} have a ride home? | Is it still needed?
Note re {X}. | {He} is on leave until Monday. | It is mentioned twice in the old chart.
Any news on {X}? | {He} was going to call the family. | It was not in the handover sheet.
{X} again today. | {He} brought {his} own pillow. | It was also recorded in {year}.
Team discussed {X}. | {He} joins the rota next month. | It does not change the plan.
*Left a message about {X}. | {He} is hard of hearing. | It needs to be added to the form.
*Still thinking about {X}. | {He} seemed upset after the visit. | It may not be relevant here.
*{X} came up at the meeting. | {He} offered to take the case. | It was left off the summary.
"""),
    "disease": bank("""
Main concern: {X}. | {He} cannot manage the stairs. | It has not responded to treatment.
Family wants to talk about {X}. | {He} is their cousin. | It runs on the mother's side.
*Further to our talk on {X}: | {he} has agreed to come in. | it is now confirmed on biopsy.
"""),
    "sign": bank("""
Exam today: {X}. | {He} did the exam before lunch. | It was negative on both sides.
*Please recheck {X}. | {He} was dizzy when standing. | It was doubtful this morning.
"""),
    "test": bank("""
Chasing {X}. | {He} has the only copy of the report. | It was sent to the lab on time.
*Where are we with {X}? | {He} was due back at noon. | It was requested two days ago.
"""),
    "procedure": bank("""
Theatre asked about {X}. | {He} is scrubbing in now. | It is booked as the second case.
*Surgical plan depends on {X}. | {He} has the final say. | It was done once before.
"""),
    "device": bank("""
Problem with {X} this morning. | {He} was late for the round. | It was leaking and had to be changed.
*Please check {X}. | {He} looked pale earlier. | It may be blocked.
"""),
    "drug": bank("""
Ran out of {X}. | {He} was the last one on shift. | It is on order from pharmacy.
*Asked for {X}. | {He} was in clinic. | It was not in the cupboard.
"""),
    "anatomy": bank("""
*Closer look at {X}. | {He} seems more confused. | It is thickened on the scan.
"""),
}  # fmt: skip
PAIRS = {
    kind: tuple([tuple(part.strip() for part in s.split("|")) for s in part] for part in both)
    for kind, both in PAIRS.items()
}

# the same word in both roles
BOTH = bank("""
@{title} {E} asked about {P}.
@{E}, {first}. {P} documented.
@{title} {E}: {P} noted today.
Dr. {E} has seen the patient. {P} discussed.
Dr {E} confirmed {P}.
{P} reviewed by Dr. {E}.
@Patient {E}; {P}; {dx}.
*@{first} {E}, {age}. {P}.
*{P} - discussed with Dr. {E}, no action.
*@{title} {E} read about {P} online.
*Signed off by {E}. Summary: {P}.
""")

IDENTIFIER = bank("""
Admitted {date} and discharged {shortdate}.
Date of birth {dob}.
DOB: {dob}. MRN: {mrn}.
Next appointment {date} at {time}.
Last seen on {shortdate}.
Symptoms began on {monthday}.
Surgery in {monthyear}.
Call {him} on {phone}.
Tel {phone}, fax {fax}.
Home phone: {phone}
Email: {email}
Results can be sent to {email}.
Lives at {street}, {town}.
Address: {street}, {town} {zip}
Moved here from {town} last year.
Transferred from {hosp}.
Followed at {hosp}.
Chart number {mrn}, insurance {idnum}.
Policy no. {idnum}
Specimen {idnum} received {date}.
{He} is {age90} and lives alone.
{age90} y/o, independent.
Seen at {hosp} on {shortdate} for the same problem.
Pharmacy in {town}, phone {phone}.
*Was an inpatient at {hosp} until {monthday}.
*Contact number {phone} ({relative}).
*Born {dob}, file {mrn}.
*Mail to {street}, {town}, {zip}.
*Reach the clinic at {email} or {phone}.
*{His} mother died at {age90}.
*Health card {idnum}, expires {monthyear}.
*Stitches out {shortdate}.
*Comes from {town}; works in {town2}.
""")

FILLER = bank("""
BP {bp}, HR {hr}, afebrile.
Vitals stable.
Obs stable, sats {sat}% on room air.
Bloods normal.
CRP {n}, WBC normal.
No known drug allergies.
NKDA.
Medications unchanged.
Eating and drinking.
Chest clear.
Abdomen soft, non-tender.
ECG normal sinus rhythm.
Pain {pain}/10.
Non-smoker, occasional alcohol.
Walks without help.
Follow-up in {n} weeks.
Return if worse.
Continue current treatment.
Chest X-ray clear.
Urine dip negative.
Temp 37.{pain}, pulse {hr}.
No fever, no vomiting.
Discharge tomorrow if stable.
Repeat potassium in the morning.
Background of {dx}.
*Looks comfortable at rest.
*Glucose within range.
*No red flags.
*Mobilising with the team.
*Awaiting bed.
*Creatinine stable since {year}.
""")

# each layout puts the body sentences in {body}. `patient_` slots vanish when the target is the
# patient, so that no note names two different patients.
LAYOUT = bank("""
Clinic note, {date}. MRN {mrn}.|{body}|Signed, Dr. {doc}.
{body}
{body}
{age}{MF}. {body}
ED note {time}|{body}
Dear Dr. {doc},|Re: {patient}|{body}|Yours sincerely,|{dfirst} {doc2}
{time} {body} - {doc}, RN
Hospital: {hosp}|MRN: {mrn}|Date: {shortdate}|Notes: {body}|Contact: {phone}
PROGRESS NOTE|{date}|S: {body}|P: continue.
Phone call {shortdate}. {body}
{body}|{sig}
{time} {body} {sig}
DISCHARGE SUMMARY|Patient: {patient}|Admitted: {date}|{body}|Follow-up with Dr. {doc}.
*SBAR handover|{body}|Any questions, page {doc}.
*Consult reply to Dr. {doc}|{body}|{dfirst} {doc2}, {hosp}, {date}
*Triage {time}, {age}{MF}|{body}
""")

DIAGNOSES = """hypertension|asthma|type 2 diabetes|osteoarthritis|hypothyroidism|migraine|gout|COPD
|atrial fibrillation|iron deficiency anemia|psoriasis|chronic kidney disease|depression|epilepsy
|heart failure|osteoporosis|pneumonia|sleep apnea|eczema|high cholesterol""".replace("\n", "")
DIAGNOSES = DIAGNOSES.split("|")
SYMPTOMS = """fatigue|palpitations|joint pain|a persistent cough|abdominal pain|dizziness|a new rash
|weight loss|numbness in both hands|headaches|shortness of breath|nausea|ankle swelling|fever
|chest tightness|blurred vision|diarrhea|knee pain|trouble sleeping|burning on urination
""".replace("\n", "").split("|")
RELATIVES = "wife husband son daughter mother father sister brother aunt uncle cousin".split()

STREETS = "Main St|Church Road|Maple Avenue|King Street|Birch Crescent|Station Rd|Oak Lane|Park Ave"
STREETS = (STREETS + "|Mill Road|Queen Street|Bridge St|Elm Drive|Victoria Road|2nd Ave").split("|")
TOWNS = bank("""
Dundas|Dayton|Springfield|Guelph|Kingston|Reading|Salem|Burlington|Oakville|Lancaster|Bristol
Columbus|Windsor|Milton|Preston|Moncton|Auburn|Franklin|Georgetown|Chester|Clayton|Barrie|Whitby
*Peterborough|Halifax|Lincoln|Arlington|Madison|Stratford|Newport|Cambridge|Ashland|Warwick
""")
TOWNS = tuple([t for line in part for t in line.split("|")] for part in TOWNS)
HOSPITALS = bank("""
{town} General Hospital|{town} Medical Center|St. {first} Hospital|{last} Memorial Hospital|{town} Clinic
St. {first} Medical Centre|{town} Regional Hospital|{last} Family Practice|Lakeview Hospital|UHN
*{last} Health Centre|{town} District Hospital|Northside Walk-in Clinic|Our Lady of {town} Hospital
""")
HOSPITALS = tuple([t for line in part for t in line.split("|")] for part in HOSPITALS)
