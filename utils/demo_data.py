"""Synthetic demo data so the app works without a Gemini key. Not real patient data."""

DEMO_PRESCRIPTION = {
    "patient_name": "Ravi Kumar (demo)", "age": "58", "diagnosis": "Type 2 diabetes, hypertension",
    "allergies": "None known", "instructions": "Low sugar diet, daily walk", "follow_up": "After 3 months",
    "warning_signs": "",
    "medicines": [
        {"name": "Metformin", "dose": "500 mg", "frequency": "BD", "duration": "3 months", "route": "Oral"},
        {"name": "Amlodipine", "dose": "5 mg", "frequency": "OD", "duration": "3 months", "route": "Oral"},
        {"name": "Pantoprazole", "dose": "40 mg", "frequency": "OD", "duration": "1 month", "route": "Oral"},
        {"name": "Glimepiride", "dose": "1 mg", "frequency": "OD", "duration": "3 months", "route": "Oral"},
    ],
}

DEMO_DISCHARGE = {
    "patient_name": "Ravi Kumar (demo)", "age": "58",
    "diagnosis": "Type 2 diabetes with hypertension, mild chest discomfort (resolved)",
    "allergies": "", "instructions": "Low salt, low sugar diet. Avoid heavy exertion for 1 week.",
    "follow_up": "", "warning_signs": "Chest pain, breathlessness, fainting",
    "medicines": [
        {"name": "Metformin", "dose": "1000 mg", "frequency": "BD", "duration": "3 months", "route": "Oral"},
        {"name": "Amlodipine", "dose": "5 mg", "frequency": "Once daily", "duration": "3 months", "route": "Oral"},
        {"name": "Telmisartan", "dose": "40 mg", "frequency": "OD", "duration": "3 months", "route": "Oral"},
        {"name": "Atorvastatin", "dose": "20 mg", "frequency": "At night", "duration": "", "route": "Oral"},
        {"name": "Glimepiride", "dose": "1 mg", "frequency": "BD", "duration": "3 months", "route": "Oral"},
    ],
}

DEMO_EXPLANATION = {
    "english": ("Your discharge summary shows a few changes compared with your earlier prescription. "
                "Metformin is now 1000 mg instead of 500 mg. Glimepiride is now listed twice a day instead of once. "
                "Telmisartan and Atorvastatin are new medicines. Pantoprazole is not on the new list, so please ask "
                "your doctor whether that was intentional. Some details are missing: the follow-up date, allergy "
                "information, and how long to take Atorvastatin. Do not stop or change any medicine on your own. "
                "Please confirm every difference with your doctor or pharmacist."),
    "tamil": ("உங்கள் முந்தைய மருந்துச் சீட்டுடன் ஒப்பிடும்போது, டிஸ்சார்ஜ் சுருக்கத்தில் சில மாற்றங்கள் உள்ளன. "
              "மெட்ஃபார்மின் அளவு 500 mg-இலிருந்து 1000 mg ஆக மாற்றப்பட்டுள்ளது. "
              "கிளைமிபிரைடு இப்போது ஒரு நாளைக்கு இரண்டு முறை என்று உள்ளது. "
              "டெல்மிசார்டன் மற்றும் அடோர்வாஸ்டாடின் புதிய மருந்துகள். "
              "பான்டோப்ரசோல் புதிய பட்டியலில் இல்லை; இது வேண்டுமென்றே நிறுத்தப்பட்டதா என்று மருத்துவரிடம் கேளுங்கள். "
              "மீண்டும் வர வேண்டிய தேதி, ஒவ்வாமை தகவல், அடோர்வாஸ்டாடினை எத்தனை நாள் எடுக்க வேண்டும் என்பது ஆகியவை குறிப்பிடப்படவில்லை. "
              "மருத்துவரிடம் கேட்காமல் எந்த மருந்தையும் நிறுத்தவோ மாற்றவோ வேண்டாம்."),
}

DEMO_QUESTIONS = {
    "English": [
        {"question": "Which medicine had its dose increased at discharge?",
         "options": ["Metformin", "Amlodipine", "Telmisartan", "Atorvastatin"], "answer_index": 0,
         "explanation": "Metformin changed from 500 mg to 1000 mg."},
        {"question": "A medicine from your old prescription is missing from the new list. What should you do?",
         "options": ["Stop taking it yourself", "Keep taking it without asking anyone",
                     "Ask your doctor or pharmacist", "Ask a neighbour"], "answer_index": 2,
         "explanation": "Only the prescriber can confirm whether a medicine was stopped on purpose."},
        {"question": "When is Atorvastatin to be taken?",
         "options": ["Morning", "At night", "Afternoon", "Only when needed"], "answer_index": 1,
         "explanation": "The discharge summary says at night."},
    ],
    "Tamil": [
        {"question": "டிஸ்சார்ஜின்போது எந்த மருந்தின் அளவு அதிகரிக்கப்பட்டது?",
         "options": ["மெட்ஃபார்மின்", "அம்லோடிபின்", "டெல்மிசார்டன்", "அடோர்வாஸ்டாடின்"], "answer_index": 0,
         "explanation": "மெட்ஃபார்மின் 500 mg-இலிருந்து 1000 mg ஆக மாறியுள்ளது."},
        {"question": "பழைய மருந்துச் சீட்டில் இருந்த மருந்து புதிய பட்டியலில் இல்லை. என்ன செய்ய வேண்டும்?",
         "options": ["நானே நிறுத்த வேண்டும்", "யாரிடமும் கேட்காமல் தொடர வேண்டும்",
                     "மருத்துவர் அல்லது மருந்தாளரிடம் கேட்க வேண்டும்", "அண்டை வீட்டாரிடம் கேட்க வேண்டும்"],
         "answer_index": 2, "explanation": "மருந்து வேண்டுமென்றே நிறுத்தப்பட்டதா என்பதை மருத்துவரே உறுதிசெய்ய முடியும்."},
        {"question": "அடோர்வாஸ்டாடினை எப்போது எடுக்க வேண்டும்?",
         "options": ["காலை", "இரவு", "மதியம்", "தேவைப்பட்டால் மட்டும்"], "answer_index": 1,
         "explanation": "டிஸ்சார்ஜ் சுருக்கத்தில் இரவு என்று உள்ளது."},
    ],
}
