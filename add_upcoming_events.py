import json

path = "D:\\Srujan hackathon\\codeX\\backend\\data\\kb.json"

with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Replace upcoming events with better keyword-rich bilingual text
upcoming_events = [
    {
        "id": "kb_event_annual_sports_meet_2026",
        "category": "events",
        "title": "Annual Sports Meet 2026",
        "aliases": ["Annual Sports Meet", "Sports Meet", "15 December", "खेलकूद", "वार्षिक खेल", "upcoming events", "sports events"],
        "text": "Sample University upcoming events: Annual Sports Meet will be held on 15 December 2026 at Sports Ground, 9:00 AM. वार्षिक खेलकूद 15 दिसंबर 2026 को Sports Ground पर सुबह 9:00 बजे होगा। Upcoming sports events include track, field and team competitions.",
        "source": "Sample University - college website"
    },
    {
        "id": "kb_event_cultural_fest_2026",
        "category": "events",
        "title": "Cultural Fest 2026",
        "aliases": ["Cultural Fest", "सांस्कृतिक उत्सव", "20 December", "सांस्कृतिक कार्यक्रम", "upcoming events", "cultural events"],
        "text": "Sample University upcoming events: Cultural Fest will be held on 20 December 2026 at Auditorium, 10:00 AM. सांस्कृतिक उत्सव 20 दिसंबर 2026 को Auditorium पर सुबह 10:00 बजे होगा। Upcoming cultural events include music, dance and drama performances.",
        "source": "Sample University - college website"
    },
    {
        "id": "kb_event_science_exhibition_2027",
        "category": "events",
        "title": "Science Exhibition 2027",
        "aliases": ["Science Exhibition", "विज्ञान प्रदर्शनी", "05 January", "साइंस एग्जिबिशन", "upcoming events", "science events"],
        "text": "Sample University upcoming events: Science Exhibition will be held on 05 January 2027 at Science Block, 11:00 AM. विज्ञान प्रदर्शनी 05 जनवरी 2027 को Science Block पर सुबह 11:00 बजे होगी। Upcoming science events include student projects and experiments display.",
        "source": "Sample University - college website"
    },
    {
        "id": "kb_event_placement_drive_2027",
        "category": "events",
        "title": "Placement Drive 2027",
        "aliases": ["Placement Drive", "प्लेसमेंट ड्राइव", "12 January", "प्लेसमेंट कार्यक्रम", "upcoming events", "placement events"],
        "text": "Sample University upcoming events: Placement Drive will be held on 12 January 2027 at Seminar Hall, 9:30 AM. प्लेसमेंट ड्राइव 12 जनवरी 2027 को Seminar Hall पर सुबह 9:30 बजे होगा। Upcoming placement events include company interviews and job offers.",
        "source": "Sample University - college website"
    },
    {
        "id": "kb_event_hackathon_2027",
        "category": "events",
        "title": "Hackathon 2027",
        "aliases": ["Hackathon", "हैकाथॉन", "20 January", "हैकाथॉन कार्यक्रम", "upcoming events", "coding events"],
        "text": "Sample University upcoming events: Hackathon 2027 will be held on 20 January 2027 at Computer Lab, 9:00 AM. हैकाथॉन 2027 20 जनवरी 2027 को Computer Lab पर सुबह 9:00 बजे होगा। Upcoming coding events include programming competitions.",
        "source": "Sample University - college website"
    },
    {
        "id": "kb_event_convocation_2027",
        "category": "events",
        "title": "Convocation Ceremony 2027",
        "aliases": ["Convocation", "दीक्षांत समारोह", "28 January", "दीक्षांत", "upcoming events", "ceremony events"],
        "text": "Sample University upcoming events: Convocation Ceremony will be held on 28 January 2027 at Auditorium, 10:00 AM. दीक्षांत समारोह 28 जनवरी 2027 को Auditorium पर सुबह 10:00 बजे होगा। Upcoming ceremony events include degree distribution and guest speech.",
        "source": "Sample University - college website"
    },
]

# Replace existing upcoming events with new bilingual keyword-rich text
upcoming_ids = {ev["id"] for ev in upcoming_events}
data = [r for r in data if r["id"] not in upcoming_ids]
data.extend(upcoming_events)

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Replaced {len(upcoming_events)} upcoming events with keyword-rich text. Total records: {len(data)}")
