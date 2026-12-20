"""Sentence frames and filler text. Every mention slot carries its own gold label.

Slots that become gold spans:
  {E} {E_UP}                the target surname, used for a person          -> NAME
  {C} {C_UP} {C_poss}       the target eponym, used for a condition        -> CLINICAL
  {C_cond} {C_cond_UP}      eponym plus head noun, only the eponym labelled -> CLINICAL
  {first} {last} {doc} ...  incidental people                              -> NAME
Every other slot is plain text.

HELD_OUT frames never appear in train or validation notes.
"""

DISEASE = {
    "D01": "History of {C_cond}, diagnosed in {year}.",
    "D02": "PMH: {dx}, {C}, {dx2}.",
    "D03": "Assessment: {C_cond}, stable on current treatment.",
    "D04": "{He} was referred with suspected {C_cond}; results are pending.",
    "D05": "Family history is notable for {C_cond} in a first-degree relative.",
    "D06": "Problem list: 1. {C_cond}, no change to plan. 2. {Dx}, continue current dose.",
    "D07": "The main question today is whether this could be {C_cond}.",
    "D08": "Known {C_poss}, followed by the specialist clinic since {year}.",
    "D09": "DIAGNOSIS: {C_cond_UP}",
    "D10": "We discussed {C_cond} and gave {him} a leaflet to take home.",
    "D11": "No features to suggest {C_cond} on examination.",
    "D12": "Impression: ?{C}. Bloods sent.",
    "D13": "Older notes mention {C_cond}, although the original report is not available.",
    "D14": "{C_cond} was confirmed by the specialist team in {year}.",
}

# Frames where the target surname belongs to the patient open the note without naming anyone else.
NAME = {
    "N01": "{title} {E} presents with {sx}.",
    "N02": "Patient: {E}, {first}. Reason for visit: {sx}.",
    "N03": "Referred by Dr. {E} for {sx}.",
    "N04": "Discussed with Dr. {E}, who agrees with the plan.",
    "N05": "{His} daughter, Ms. {E}, was present and asked about discharge.",
    "N06": "{first} {E} was seen in clinic today with {sx}.",
    "N07": "Wound check completed by nurse {E} at {time}.",
    "N08": "{title} {E} tolerated the procedure well.",
    "N09": "Electronically signed by {dfirst} {E}, MD.",
    "N10": "PATIENT NAME: {E_UP}, {first_UP}",
    "N11": "cc: Dr. {dfirst} {E}, family physician.",
    "N12": "I explained the results to {title} {E} and {he} had no further questions.",
    "N13": "Called {title} {E} at home; no answer, message left.",
    "N14": "Next of kin: {nfirst} {E} (spouse), contact number on file.",
}
TARGET_IS_PATIENT = {"N01", "N02", "N06", "N08", "N10", "N12", "N13", "B01", "B03", "B05", "B06"}

# (shared lead, person reading, condition reading). The lead is identical in both twins, so only
# the second sentence says which role the word plays.
AMBIGUOUS = {
    "A01": (
        "Discussed at handover: {X}.",
        "{He} is eating well and asked about going home.",
        "It was first diagnosed in {year} and the treatment has not changed.",
    ),
    "A02": (
        "Reason for today's call: {X}.",
        "{He} wanted to move {his} appointment to next week.",
        "It is a new diagnosis and the family wanted it explained.",
    ),
    "A03": (
        "Main item this morning was {X}.",
        "{He} slept poorly and was asking for {his} glasses.",
        "It has been on the problem list since {year}.",
    ),
    "A04": (
        "Spent most of the visit on {X}.",
        "{He} lives alone and {his} son helps with shopping.",
        "The leaflet explains what it is and how it is treated.",
    ),
    "A05": (
        "Second on the list: {X}.",
        "{He} walked to the bathroom without help.",
        "It was ruled out on testing last month, so no action is needed.",
    ),
    "A06": (
        "Team asked about {X} again.",
        "{He} has been moved to bed {bed} and is comfortable.",
        "It could explain these findings, but other causes are more likely.",
    ),
    "A07": (
        "Update on {X}.",
        "{He} phoned to say {he} will be late.",
        "It remains the working diagnosis until the tests are back.",
    ),
    "A08": (
        "Nothing new on {X} overnight.",
        "{He} was asleep at each check.",
        "It remains a possible cause, and testing continues.",
    ),
    "A09": (
        "The next question was about {X}.",
        "Can {he} go home with {his} sister on Friday?",
        "Is it inherited, and should the children be tested?",
    ),
    "A10": (
        "Re: {X}.",
        "{He} missed {his} last two appointments. Please call {him}.",
        "It was added to the problem list in error. Please remove it.",
    ),
    "A11": (
        "Please see my earlier note on {X}.",
        "{He} has since changed address and phone number.",
        "It was diagnosed elsewhere, and we are waiting for the records.",
    ),
    "A12": (
        "Briefly, {X}.",
        "{He} was pleasant and answered every question.",
        "It is the likeliest diagnosis, and treatment can start now.",
    ),
}

# The same string in both roles in one note.
COLLISION = {
    "B01": "{title} {E} has a history of {C_cond}.",
    "B02": "Dr. {E} has reviewed the results and does not think this is {C_cond}.",
    "B03": "{first} {E} attended with questions about {C_cond}, which {his} mother also had.",
    "B04": "Seen with Dr. {E}. The working diagnosis remains {C_cond}.",
    "B05": "Patient: {E}, {first}. PMH: {C}, {dx}.",
    "B06": "{title} {E} asked whether {C} was the cause of {his} symptoms.",
}

HELD_OUT = {
    *("D05", "D09", "D12", "D14"),
    *("N05", "N10", "N13", "N14"),
    *("A03", "A06", "A09", "A12"),
    *("B05", "B06"),
}

HEADERS = [
    "Clinic note, {date}. MRN {mrn}.",
    "Progress note {date}. MRN {mrn}.",
    "Ward round, {date}. Record {mrn}.",
    "Telephone encounter {date}. MRN {mrn}.",
]
OPEN_NAMED = [
    "{title} {last} is {an} {age}-year-old {man}.",
    "{first} {last}, {age}, attends for review.",
    "Reviewed {title} {last}, {an} {age}-year-old {man}.",
]
OPEN_UNNAMED = [
    "{age}-year-old {man}, seen for review.",
    "The patient is {an} {age}-year-old {man}.",
]
FILLER = [
    "BP {bp}, pulse {hr}, afebrile.",
    "Routine bloods are unremarkable.",
    "No new allergies.",
    "Current medication list reviewed and unchanged.",
    "Chest clear, abdomen soft and non-tender.",
    "Weight is stable since the last visit.",
    "Eating and drinking normally.",
    "Repeat bloods in {weeks} weeks.",
    "Follow-up in {weeks} weeks or sooner if symptoms worsen.",
    "Imaging was requested and is booked for next month.",
    "Pain is controlled with acetaminophen.",
    "Vaccinations are up to date.",
    "Sleep has improved.",
    "Safety-net advice given.",
]
SIGN_OFF = [
    "Signed, Dr. {doc}.",
    "Dictated by {dfirst} {doc}, MD.",
    "{doc}, RN",
    "Reviewed with Dr. {doc}.",
]

DIAGNOSES = [
    *("hypertension", "asthma", "type 2 diabetes", "osteoarthritis", "hypothyroidism"),
    *("migraine", "atrial fibrillation", "iron deficiency anemia", "gout", "psoriasis"),
]
SYMPTOMS = [
    *("fatigue", "palpitations", "joint pain", "a persistent cough", "abdominal pain"),
    *("dizziness", "weight loss", "a new rash", "numbness in both hands", "recurrent headaches"),
]
FIRST_F = "Amara Beatriz Chloe Deepa Elena Fatima Grace Hannah Ines Jasmine Keiko Linda Mei Nadia Olivia Priya Rosa Susan Thandiwe Yuki".split()  # noqa: E501
FIRST_M = "Ahmed Ben Carlos David Emeka Felix George Hiroshi Ivan James Kofi Luis Marco Nikhil Omar Paul Rafael Samuel Tomasz Wei".split()  # noqa: E501
