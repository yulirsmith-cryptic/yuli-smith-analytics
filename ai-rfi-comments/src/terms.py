"""Search patterns. All matching ignores upper and lower case.

Letter boundaries are left off the birth terms on purpose: some PDFs lose the spaces
between words ("newborninfants"), and a strict word match would miss them.
"""
BIRTH = (r"midwi|(?<![a-z])doula|matern(?:al|ity)|pregnan|postpartum|perinatal|prenatal|antenatal|"
         r"obstetric|ob-?gyn|childbirth|neonat|newborn|fetal|cesarean|preeclampsia|breast-?feed|lactation|"
         r"(?<!date of )(?<!dates of )\bbirth(?! ?(?:date|day|place|certificat))")

WORKERS = {
    "Physicians or doctors": r"\bphysicians?\b|\bdoctors?\b",
    "Nurses": r"\bnurses?\b|\bnursing\b",
    "Pharmacists": r"\bpharmacists?\b",
    "Therapists, psychologists, counselors": r"\b(?:psycho|physio)?therapists?\b|\bpsychologists?\b|\bcounselors?\b",
    "Social workers": r"\bsocial workers?\b",
    "Community health workers": r"community health workers?|\bpromotor(?:a|es)",
    "Midwives": r"midwi",
    "Doulas": r"(?<![a-z])doula",
}

CLINICAL_AREAS = {
    "Mental health": r"mental health|behavioral health|psychiatr|psychother|depression\b",
    "Radiology and imaging": r"radiolog|medical imaging|mammogra",
    "Cancer": r"\bcancers?\b|oncolog",
    "Diabetes": r"diabet",
    "Heart and stroke": r"cardiac|cardiolog|cardiovascular|\bstrokes?\b|heart (?:failure|disease|attack)",
    "Children's health": r"pediatric",
    "Pregnancy, birth and newborns": BIRTH,
}

# HHS used several of these words in its own questions, and many commenters paste the questions in.
# Read these as background and not as a measure of what commenters chose to raise.
POLICY_TOPICS = {
    "Payment": r"reimburs|payment",
    "Privacy": r"\bprivacy\b|hipaa",
    "Transparency": r"transparen",
    "Liability": r"\bliabilit|malpractice",
    "Bias or equity": r"\bbias|\bequit|disparit",
    "Medicaid": r"\bmedicaid\b|medi-cal",
    "Rural care": r"\brural\b",
}
