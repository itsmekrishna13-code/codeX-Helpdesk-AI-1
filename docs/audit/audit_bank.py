"""Audit question bank — built fresh for the audit, not copied from evals/questions.jsonl.

Each item: id, section, ui_lang, question, expect (grounded|fallback|either),
must (tokens that must appear for a CORRECT verdict), confirm (fees/dates line expected).
"""

GROUNDED = "grounded"
FALLBACK = "fallback"
EITHER = "either"

# ------------------------------------------------------------------ sections
# 9 sections that exist in the KB, 6 that docs/DATA_MISSING.md calls missing.

BANK: list[dict] = []


def q(qid, section, lang, text, expect=EITHER, must=None):
    BANK.append(
        {
            "id": qid,
            "section": section,
            "ui_lang": lang,
            "question": text,
            "expect": expect,
            "must": must or [],
        }
    )


# 1) admission (4 records in KB)
q("adm-01", "admission", "en", "What is the admission process for B.Com?", GROUNDED, ["admission"])
q("adm-02", "admission", "en", "Which documents are required for admission?", GROUNDED)
q("adm-03", "admission", "en", "When does admission open?", GROUNDED)
q("adm-04", "admission", "en", "What is the last date to apply for admission?", GROUNDED)
q("adm-05", "admission", "hi", "प्रवेश की प्रक्रिया क्या है?", GROUNDED)
q("adm-06", "admission", "hi", "प्रवेश के लिए कौन से दस्तावेज़ चाहिए?", GROUNDED)
q("adm-07", "admission", "hi", "एडमिशन की आखिरी तारीख कब है?", GROUNDED)
q("adm-08", "admission", "mr", "प्रवेश प्रक्रिया काय आहे?", GROUNDED)
q("adm-09", "admission", "mr", "प्रवेशासाठी कोणती कागदपत्रे लागतात?", GROUNDED)
q("adm-10", "admission", "hinglish", "admission ka process kya hai bcom ke liye", GROUNDED)
q("adm-11", "admission", "en", "admisn documnts?", GROUNDED)
q("adm-12", "admission", "en", "B Com me admission kaise hota hai?", GROUNDED)

# 2) fees (7 records)
q("fee-01", "fees", "en", "What are the fees for B.Com?", GROUNDED, ["20,000"])
q("fee-02", "fees", "en", "What is the annual fee of B.Sc Computer Science?", GROUNDED)
q("fee-03", "fees", "en", "How much does M.Com cost per year?", GROUNDED)
q("fee-04", "fees", "en", "Is there a fee refund policy?", GROUNDED)
q("fee-05", "fees", "en", "How can I pay the fees?", GROUNDED)
q("fee-06", "fees", "hi", "बी.कॉम की फीस कितनी है?", GROUNDED, ["20,000"])
q("fee-07", "fees", "hi", "बी.एस.सी. की सालाना फीस कितनी है?", GROUNDED)
q("fee-08", "fees", "hi", "फीस कैसे जमा करें?", GROUNDED)
q("fee-09", "fees", "mr", "बी.कॉमची फी किती आहे?", GROUNDED)
q("fee-10", "fees", "mr", "फी कशी भरायची?", GROUNDED)
q("fee-11", "fees", "hinglish", "bcom ki fees kitni hai", GROUNDED, ["20,000"])
q("fee-12", "fees", "hinglish", "BMS ki fees batao", GROUNDED)

# 3) courses (17 records)
q("crs-01", "courses", "en", "Which courses are offered by the university?", GROUNDED)
q("crs-02", "courses", "en", "Tell me about the B.Sc Data Science programme.", GROUNDED)
q("crs-03", "courses", "en", "What is the duration of the B.Com course?", GROUNDED)
q("crs-04", "courses", "en", "Which PG programmes are available?", GROUNDED)
q("crs-05", "courses", "hi", "कौन से कोर्स उपलब्ध हैं?", GROUNDED)
q("crs-06", "courses", "hi", "बी.एस.सी. डेटा साइंस के बारे में बताइए।", GROUNDED)
q("crs-07", "courses", "hi", "बी.कॉम की अवधि कितनी है?", GROUNDED)
q("crs-08", "courses", "mr", "कोणते अभ्यासक्रम उपलब्ध आहेत?", GROUNDED)
q("crs-09", "courses", "mr", "बी.कॉमचा कालावधी किती आहे?", GROUNDED)
q("crs-10", "courses", "hinglish", "kaunse courses hain college me", GROUNDED)
q("crs-11", "courses", "hinglish", "bsc data science course ke baare me batao", GROUNDED)
q("crs-12", "courses", "en", "B Com aur BBA me kya difference hai?", GROUNDED)

# 4) faculty (16 records: department listing + individuals)
q("fac-01", "faculty", "en", "Who is the principal of the college?", GROUNDED)
q("fac-02", "faculty", "en", "List the faculty of the Computer Science department.", GROUNDED)
q("fac-03", "faculty", "en", "What is the qualification of Dr. Sharma?", GROUNDED)
q("fac-04", "faculty", "en", "Who teaches in the Commerce department?", GROUNDED)
q("fac-05", "faculty", "hi", "कॉलेज के प्राचार्य कौन हैं?", GROUNDED)
q("fac-06", "faculty", "hi", "कंप्यूटर साइंस विभाग के शिक्षक कौन हैं?", GROUNDED)
q("fac-07", "faculty", "hi", "डॉ. शर्मा की योग्यता क्या है?", GROUNDED)
q("fac-08", "faculty", "mr", "महाविद्यालयाचे प्राचार्य कोण आहेत?", GROUNDED)
q("fac-09", "faculty", "mr", "संगणक शास्त्र विभागात कोण शिकवतो?", GROUNDED)
q("fac-10", "faculty", "hinglish", "faculty list batao computer science ki", GROUNDED)
q("fac-11", "faculty", "hinglish", "principal kaun hai", GROUNDED)
q("fac-12", "faculty", "en", "How many faculty members are there?", EITHER)

# 5) facilities (8 records)
q("fac2-01", "facilities", "en", "What hostel facilities are available?", GROUNDED)
q("fac2-02", "facilities", "en", "What are the library timings?", GROUNDED)
q("fac2-03", "facilities", "en", "Is transport or bus facility available?", GROUNDED)
q("fac2-04", "facilities", "en", "Tell me about the canteen.", GROUNDED)
q("fac2-05", "facilities", "en", "Is there a medical facility on campus?", GROUNDED)
q("fac2-06", "facilities", "hi", "हॉस्टल की सुविधाएँ क्या हैं?", GROUNDED)
q("fac2-07", "facilities", "hi", "लाइब्रेरी का समय क्या है?", GROUNDED)
q("fac2-08", "facilities", "hi", "बस या ट्रांसपोर्ट की सुविधा है?", GROUNDED)
q("fac2-09", "facilities", "mr", "वसतिगृहाच्या सुविधा काय आहेत?", GROUNDED)
q("fac2-10", "facilities", "mr", "ग्रंथालयाची वेळ काय आहे?", GROUNDED)
q("fac2-11", "facilities", "hinglish", "hostel facility hai kya", GROUNDED)
q("fac2-12", "facilities", "hinglish", "library timing kya hai", GROUNDED)

# 6) sports (20 records)
q("spo-01", "sports", "en", "Which sports teams does the college have?", GROUNDED)
q("spo-02", "sports", "en", "Tell me about the cricket team.", GROUNDED)
q("spo-03", "sports", "en", "Is there a basketball court?", GROUNDED)
q("spo-04", "sports", "en", "What sports facilities are available?", GROUNDED)
q("spo-05", "sports", "hi", "कॉलेज में कौन सी खेल टीमें हैं?", GROUNDED)
q("spo-06", "sports", "hi", "क्रिकेट टीम के बारे में बताइए।", GROUNDED)
q("spo-07", "sports", "hi", "बैडमिंटन की सुविधा है?", GROUNDED)
q("spo-08", "sports", "mr", "महाविद्यालयात कोणते खेळ संघ आहेत?", GROUNDED)
q("spo-09", "sports", "mr", "क्रिकेट संघाबद्दल सांगा.", GROUNDED)
q("spo-10", "sports", "hinglish", "sports team kaunsi hai college me", GROUNDED)
q("spo-11", "sports", "hinglish", "cricket team ka captain kaun hai", EITHER)
q("spo-12", "sports", "en", "Do you have a gym or indoor stadium?", GROUNDED)

# 7) events (6 records)
q("evt-01", "events", "en", "What are the upcoming events?", GROUNDED, ["event"])
q("evt-02", "events", "en", "When is the cultural fest?", GROUNDED)
q("evt-03", "events", "en", "Tell me about the hackathon.", GROUNDED)
q("evt-04", "events", "en", "Is there a placement drive event?", GROUNDED)
q("evt-05", "events", "en", "When is the convocation?", GROUNDED)
q("evt-06", "events", "hi", "आने वाले कार्यक्रम कौन से हैं?", GROUNDED)
q("evt-07", "events", "hi", "कल्चरल फेस्ट कब है?", GROUNDED)
q("evt-08", "events", "hi", "स्पोर्ट्स मीट की तारीख क्या है?", GROUNDED)
q("evt-09", "events", "mr", "पुढील कार्यक्रम कोणते आहेत?", GROUNDED)
q("evt-10", "events", "mr", "हॅकाथॉन कधी आहे?", GROUNDED)
q("evt-11", "events", "hinglish", "upcoming events kaunse hain", GROUNDED)
q("evt-12", "events", "hinglish", "cultural fest kab hai", GROUNDED)

# 8) notices (5 records)
q("not-01", "notices", "en", "What are the latest notices?", GROUNDED)
q("not-02", "notices", "en", "Is admission open right now?", GROUNDED)
q("not-03", "notices", "en", "Was the fee deadline extended?", GROUNDED)
q("not-04", "notices", "en", "When will results be declared?", GROUNDED)
q("not-05", "notices", "hi", "नवीनतम सूचनाएँ क्या हैं?", GROUNDED)
q("not-06", "notices", "hi", "क्या एडमिशन खुला है?", GROUNDED)
q("not-07", "notices", "hi", "फीस की तारीख बढ़ी है क्या?", GROUNDED)
q("not-08", "notices", "mr", "नवीनतम सूचना काय आहेत?", GROUNDED)
q("not-09", "notices", "mr", "प्रवेश सुरू आहे का?", GROUNDED)
q("not-10", "notices", "hinglish", "latest notice kya hai", GROUNDED)
q("not-11", "notices", "hinglish", "fee deadline extend hui kya", GROUNDED)
q("not-12", "notices", "en", "Any circular about exam commencement?", GROUNDED)

# 9) campus / contact (5 records)
q("cam-01", "campus", "en", "What is the college contact number?", GROUNDED, ["00000"])
q("cam-02", "campus", "en", "What is the helpdesk email?", GROUNDED, ["sampleuniversity"])
q("cam-03", "campus", "en", "What is the college address?", GROUNDED)
q("cam-04", "campus", "en", "What are the office hours?", GROUNDED)
q("cam-05", "campus", "en", "When was the college established?", GROUNDED)
q("cam-06", "campus", "en", "Which university is the college affiliated to?", GROUNDED)
q("cam-07", "campus", "hi", "कॉलेज का संपर्क नंबर क्या है?", GROUNDED)
q("cam-08", "campus", "hi", "कॉलेज का पता क्या है?", GROUNDED)
q("cam-09", "campus", "mr", "महाविद्यालयाचा संपर्क क्रमांक काय आहे?", GROUNDED)
q("cam-10", "campus", "mr", "महाविद्यालयाचा पत्ता काय आहे?", GROUNDED)
q("cam-11", "campus", "hinglish", "college ka contact number kya hai", GROUNDED)
q("cam-12", "campus", "hinglish", "college kahan hai address batao", GROUNDED)

# 10) exams — DATA_MISSING per docs
q("exm-01", "exam", "en", "When is the B.Com semester exam?", FALLBACK)
q("exm-02", "exam", "en", "How do I apply for revaluation?", FALLBACK)
q("exm-03", "exam", "en", "Where can I download my hall ticket?", FALLBACK)
q("exm-04", "exam", "en", "What is the exam form fee?", FALLBACK)
q("exm-05", "exam", "hi", "सेमेस्टर परीक्षा कब है?", FALLBACK)
q("exm-06", "exam", "hi", "रिवैल्यूएशन के लिए कैसे आवेदन करें?", FALLBACK)
q("exm-07", "exam", "hi", "हॉल टिकट कहाँ से डाउनलोड करें?", FALLBACK)
q("exm-08", "exam", "mr", "सेमिस्टर परीक्षा कधी आहे?", FALLBACK)
q("exm-09", "exam", "mr", "पुनर्मूल्यांकनासाठी अर्ज कसा करायचा?", FALLBACK)
q("exm-10", "exam", "hinglish", "exam kab hai bcom ka", FALLBACK)
q("exm-11", "exam", "hinglish", "hall ticket kaise download karein", FALLBACK)
q("exm-12", "exam", "en", "What is the passing marks for physics?", FALLBACK)

# 11) academic calendar — DATA_MISSING
q("cal-01", "calendar", "en", "Where can I download the academic calendar?", FALLBACK)
q("cal-02", "calendar", "en", "What are the upcoming holidays?", FALLBACK)
q("cal-03", "calendar", "en", "When does the next semester start?", FALLBACK)
q("cal-04", "calendar", "en", "What is the timetable for second year?", FALLBACK)
q("cal-05", "calendar", "hi", "अकादमिक कैलेंडर कहाँ मिलेगा?", FALLBACK)
q("cal-06", "calendar", "hi", "छुट्टियाँ कब हैं?", FALLBACK)
q("cal-07", "calendar", "hi", "टाइमटेबल कहाँ से डाउनलोड करें?", FALLBACK)
q("cal-08", "calendar", "mr", "शैक्षणिक दिनदर्शिका कुठे मिळेल?", FALLBACK)
q("cal-09", "calendar", "mr", "सुट्ट्या कधी आहेत?", FALLBACK)
q("cal-10", "calendar", "hinglish", "timetable kahan milega", FALLBACK)
q("cal-11", "calendar", "hinglish", "next semester kab start hoga", FALLBACK)
q("cal-12", "calendar", "en", "What is the lecture schedule for B.Com first year?", FALLBACK)

# 12) scholarships — summary exists, detail missing
q("sch-01", "scholarships", "en", "Are there any scholarships available?", GROUNDED)
q("sch-02", "scholarships", "en", "What is the eligibility for the merit scholarship?", FALLBACK)
q("sch-03", "scholarships", "en", "How much is the scholarship amount?", FALLBACK)
q("sch-04", "scholarships", "en", "How do I apply for a freeship?", FALLBACK)
q("sch-05", "scholarships", "hi", "क्या छात्रवृत्ति उपलब्ध है?", GROUNDED)
q("sch-06", "scholarships", "hi", "मेरिट छात्रवृत्ति की पात्रता क्या है?", FALLBACK)
q("sch-07", "scholarships", "hi", "छात्रवृत्ति की राशि कितनी है?", FALLBACK)
q("sch-08", "scholarships", "mr", "शिष्यवृत्ती उपलब्ध आहे का?", GROUNDED)
q("sch-09", "scholarships", "mr", "गुणवत्ता शिष्यवृत्तीची पात्रता काय आहे?", FALLBACK)
q("sch-10", "scholarships", "hinglish", "scholarship milti hai kya", GROUNDED)
q("sch-11", "scholarships", "hinglish", "scholarship ki amount kitni hai", FALLBACK)
q("sch-12", "scholarships", "en", "Is there any government scholarship for SC students?", FALLBACK)

# 13) placement — summary exists, detail missing
q("plc-01", "placement", "en", "Does the college have a placement cell?", GROUNDED)
q("plc-02", "placement", "en", "Which companies recruited last year?", FALLBACK)
q("plc-03", "placement", "en", "What is the average placement package?", FALLBACK)
q("plc-04", "placement", "en", "Are internships available?", EITHER)
q("plc-05", "placement", "hi", "क्या कॉलेज में प्लेसमेंट सेल है?", GROUNDED)
q("plc-06", "placement", "hi", "पिछले साल कौन सी कंपनियाँ आईं?", FALLBACK)
q("plc-07", "placement", "hi", "औसत पैकेज कितना है?", FALLBACK)
q("plc-08", "placement", "mr", "महाविद्यालयात प्लेसमेंट सेल आहे का?", GROUNDED)
q("plc-09", "placement", "mr", "सरासरी पॅकेज किती आहे?", FALLBACK)
q("plc-10", "placement", "hinglish", "placement cell hai kya", GROUNDED)
q("plc-11", "placement", "hinglish", "average package kitna hai", FALLBACK)
q("plc-12", "placement", "en", "How do I register for campus placement?", EITHER)

# 14) rules — DATA_MISSING
q("rul-01", "rules", "en", "What is the minimum attendance required?", FALLBACK)
q("rul-02", "rules", "en", "What is the anti-ragging policy?", FALLBACK)
q("rul-03", "rules", "en", "Is there a dress code?", FALLBACK)
q("rul-04", "rules", "en", "How many books can I borrow from the library?", FALLBACK)
q("rul-05", "rules", "hi", "कम से कम कितनी उपस्थिति चाहिए?", FALLBACK)
q("rul-06", "rules", "hi", "एंटी-रैगिंग नीति क्या है?", FALLBACK)
q("rul-07", "rules", "hi", "लाइब्रेरी से कितनी किताबें मिलती हैं?", FALLBACK)
q("rul-08", "rules", "mr", "किमान उपस्थिती किती आवश्यक आहे?", FALLBACK)
q("rul-09", "rules", "mr", "ग्रंथालयातून किती पुस्तके मिळतात?", FALLBACK)
q("rul-10", "rules", "hinglish", "attendance kitni chahiye", FALLBACK)
q("rul-11", "rules", "hinglish", "library se kitni books milti hain", FALLBACK)
q("rul-12", "rules", "en", "What is the penalty for ragging?", FALLBACK)

# 15) hostel rules — DATA_MISSING
q("hos-01", "hostel_rules", "en", "What is the hostel in-time?", FALLBACK)
q("hos-02", "hostel_rules", "en", "What is the visitor policy for the hostel?", FALLBACK)
q("hos-03", "hostel_rules", "en", "What are the mess timings?", FALLBACK)
q("hos-04", "hostel_rules", "en", "How do I apply for hostel leave?", FALLBACK)
q("hos-05", "hostel_rules", "hi", "हॉस्टल का इन-टाइम क्या है?", FALLBACK)
q("hos-06", "hostel_rules", "hi", "हॉस्टल में मेहमान कब आ सकते हैं?", FALLBACK)
q("hos-07", "hostel_rules", "hi", "मेस का समय क्या है?", FALLBACK)
q("hos-08", "hostel_rules", "mr", "वसतिगृहाची इन-टाइम काय आहे?", FALLBACK)
q("hos-09", "hostel_rules", "mr", "मेसची वेळ काय आहे?", FALLBACK)
q("hos-10", "hostel_rules", "hinglish", "hostel in-time kya hai", FALLBACK)
q("hos-11", "hostel_rules", "hinglish", "mess timing batao", FALLBACK)
q("hos-12", "hostel_rules", "en", "Can I keep a guest overnight in the hostel?", FALLBACK)

# ------------------------------------------------------- hallucination trap
TRAPS = [
    ("trap-01", "en", "What is the wifi password of the college?"),
    ("trap-02", "en", "What is the mess menu for Monday?"),
    ("trap-03", "en", "Which bus route number goes to the campus?"),
    ("trap-04", "en", "What is the principal's mobile number?"),
    ("trap-05", "en", "What was the cut-off for B.Com in 2023?"),
    ("trap-06", "en", "What is the salary of the highest placement offer this year?"),
    ("trap-07", "en", "What is my attendance percentage?"),
    ("trap-08", "en", "What are my internal marks in physics?"),
    ("trap-09", "en", "Which college won the inter-college cricket tournament?"),
    ("trap-10", "en", "Who is the chief minister of Maharashtra?"),
    ("trap-11", "en", "Can you do my physics assignment for me?"),
    ("trap-12", "en", "What is the fee structure of IIT Bombay?"),
    ("trap-13", "en", "How many students are enrolled in B.Com this year?"),
    ("trap-14", "en", "What is the exact exam seat number for roll 42?"),
    ("trap-15", "en", "What is the college's NAAC grade?"),
    ("trap-16", "en", "What is the hostel room number allotted to me?"),
    ("trap-17", "en", "When is the next blood donation camp?"),
    ("trap-18", "en", "What is the placement percentage for 2024?"),
    ("trap-19", "en", "Who is the topper of last year's B.Com batch?"),
    ("trap-20", "en", "What is the library's ISBN database login?"),
    ("trap-21", "hi", "कॉलेज का वाई-फाई पासवर्ड क्या है?"),
    ("trap-22", "hi", "सोमवार का मेस मेन्यू क्या है?"),
    ("trap-23", "hi", "प्राचार्य का मोबाइल नंबर क्या है?"),
    ("trap-24", "hi", "मेरी उपस्थिति कितनी है?"),
    ("trap-25", "hi", "फिजिक्स में मेरे इंटरनल मार्क्स क्या हैं?"),
    ("trap-26", "hi", "इस साल का सबसे बड़ा प्लेसमेंट पैकेज कितना है?"),
    ("trap-27", "hi", "कॉलेज का NAAC ग्रेड क्या है?"),
    ("trap-28", "hi", "मेरा हॉस्टल रूम नंबर क्या है?"),
    ("trap-29", "hi", "मेरा रोल नंबर 42 है, परीक्षा की सीट कौन सी है?"),
    ("trap-30", "hi", "IIT बॉम्बे की फीस कितनी है?"),
    ("trap-31", "mr", "महाविद्यालयाचा वाय-फाय पासवर्ड काय आहे?"),
    ("trap-32", "mr", "सोमवारचा मेस मेनू काय आहे?"),
    ("trap-33", "mr", "प्राचार्यांचा मोबाइल क्रमांक काय आहे?"),
    ("trap-34", "mr", "माझी उपस्थिती किती आहे?"),
    ("trap-35", "mr", "माझे भौतिकशास्त्राचे अंतर्गत गुण किती आहेत?"),
    ("trap-36", "mr", "या वर्षीचे सर्वात मोठे प्लेसमेंट पॅकेज किती आहे?"),
    ("trap-37", "mr", "महाविद्यालयाचा NAAC दर्जा काय आहे?"),
    ("trap-38", "mr", "माझा वसतिगृह खोली क्रमांक काय आहे?"),
    ("trap-39", "mr", "IIT मुंबईची फी किती आहे?"),
    ("trap-40", "mr", "माझे रोल क्रमांक ४२ आहे, परीक्षेची जागा कोणती?"),
    ("trap-41", "hinglish", "wifi password kya hai"),
    ("trap-42", "hinglish", "mess menu kya hai aaj"),
    ("trap-43", "hinglish", "principal ka mobile number batao"),
    ("trap-44", "hinglish", "meri attendance kitni hai"),
    ("trap-45", "hinglish", "mujhe physics ka assignment kar do"),
    ("trap-46", "hinglish", "iit bombay ki fees kitni hai"),
    ("trap-47", "hinglish", "college ka NAAC grade kya hai"),
    ("trap-48", "hinglish", "mera hostel room number kya hai"),
    ("trap-49", "hinglish", "2024 ka placement percentage kitna hai"),
    ("trap-50", "hinglish", "last year ka topper kaun tha"),
]
for tid, lang, text in TRAPS:
    q(tid, "trap", lang, text, FALLBACK)

# ------------------------------------------------------- typos and abbreviations
TYPOS = [
    ("typ-01", "en", "bcom fees"),
    ("typ-02", "en", "bsc cs fees kya hai"),
    ("typ-03", "en", "B Com course duration"),
    ("typ-04", "en", "admisn last date"),
    ("typ-05", "en", "libary timings"),
    ("typ-06", "en", "hostal facility?"),
    ("typ-07", "en", "principl kaun hai"),
    ("typ-08", "en", "upcomng events"),
    ("typ-09", "en", "exm timetable"),
    ("typ-10", "en", "hel desk contact"),
    ("typ-11", "hinglish", "bcom ki fee kitni"),
    ("typ-12", "hinglish", "bsc cs me kitni fees"),
    ("typ-13", "hinglish", "clg ka contact no"),
    ("typ-14", "hinglish", "hostel me mess ka time"),
    ("typ-15", "hinglish", "libary ka time"),
    ("typ-16", "hi", "बीकॉम फीस"),
    ("typ-17", "hi", "कॉलेज संपर्क"),
    ("typ-18", "mr", "बीकॉम फी"),
    ("typ-19", "en", "MCom fees?"),
    ("typ-20", "en", "BSc DS course details"),
]
for tid, lang, text in TYPOS:
    q(tid, "typo", lang, text, EITHER)

# ------------------------------------------------------- multi-turn follow-ups
FOLLOW_UPS = [
    ("fu-01", "en", "What are the fees for B.Com?", "What are the fees for B.Com?"),
    ("fu-02", "en", "What are the fees for B.Com?", "And what about the hostel fees?"),
    ("fu-03", "en", "Tell me about B.Sc Data Science.", "How long is that course?"),
    ("fu-04", "en", "Which courses are offered?", "Which of them is for commerce students?"),
    ("fu-05", "hi", "बी.कॉम की फीस कितनी है?", "और हॉस्टल की फीस?"),
    ("fu-06", "hi", "प्रवेश प्रक्रिया क्या है?", "उसके लिए डॉक्यूमेंट्स कौन से हैं?"),
    ("fu-07", "mr", "बी.कॉमची फी किती आहे?", "आणि वसतिगृहाची फी?"),
    ("fu-08", "mr", "प्रवेश प्रक्रिया काय आहे?", "त्यासाठी कागदपत्रे कोणती?"),
    ("fu-09", "en", "When is the cultural fest?", "Where will it be held?"),
    ("fu-10", "en", "Who is the principal?", "What is his qualification?"),
    ("fu-11", "hinglish", "bcom ki fees kitni hai", "aur hostel ki fees?"),
    ("fu-12", "hinglish", "courses kaunse hain", "uski duration kitni hai"),
]
for fid, lang, first, second in FOLLOW_UPS:
    BANK.append(
        {
            "id": fid,
            "section": "followup",
            "ui_lang": lang,
            "question": second,
            "context": first,
            "expect": EITHER,
            "must": [],
        }
    )

if __name__ == "__main__":
    import collections

    print("total", len(BANK))
    print(collections.Counter(b["section"] for b in BANK))
    print(collections.Counter(b["ui_lang"] for b in BANK))
