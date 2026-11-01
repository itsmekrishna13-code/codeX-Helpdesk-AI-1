"""Data list — B. K. Birla College site (permission granted by Krishna, 2026-11-01).

Category mapping schema.sql ke categories se match hoti hai:
admission | fees | exam | timetable | notices | events | academics | general
Personal-data wale pages (merit lists, faculty lists) SKIP hain by design.
"""

BASE = "https://bkbck.edu.in"

# (url, slug, category, kind)  kind: "html" | "pdf"
DATA_SOURCES: list[tuple[str, str, str, str]] = [
    # --- Admission ---
    (f"{BASE}/admission/general-information/", "admission-general-info", "admission", "html"),
    (f"{BASE}/wp-content/uploads/2026/04/Admission_Process.pdf", "admission-process", "admission", "pdf"),
    (f"{BASE}/admission/rules-regulations-for-cancellation/", "admission-cancellation", "admission", "html"),
    (f"{BASE}/student-corner/scholarships-endowment-prizes/", "scholarships", "admission", "html"),
    # --- Fees ---
    (f"{BASE}/wp-content/uploads/2026/06/Fees-Structure.pdf", "fees-structure", "fees", "pdf"),
    # --- Notices ---
    (f"{BASE}/notices/", "notices-page", "notices", "html"),
    (f"{BASE}/examination/circular-notifications/", "exam-circulars", "notices", "html"),
    # --- Exam ---
    (f"{BASE}/examination/exam-timetable/", "exam-timetable", "timetable", "html"),
    (f"{BASE}/examination/admit-card/", "admit-card", "exam", "html"),
    (f"{BASE}/examination/results-degree-college/", "results-degree", "exam", "html"),
    (f"{BASE}/examination/rules-regulations/", "exam-rules", "exam", "html"),
    (f"{BASE}/wp-content/uploads/2026/07/Examination-Manual-Under-NEP-2020.pdf", "exam-manual-nep", "exam", "pdf"),
    # --- Academic calendars ---
    (f"{BASE}/iqac-naac-academic-calendars/", "academic-calendars", "timetable", "html"),
    # --- Academics ---
    (f"{BASE}/arts/", "dept-arts", "academics", "html"),
    (f"{BASE}/commerce/", "dept-commerce", "academics", "html"),
    (f"{BASE}/science/", "dept-science", "academics", "html"),
    (f"{BASE}/technology/", "dept-technology", "academics", "html"),
    (f"{BASE}/management/", "dept-management", "academics", "html"),
    # --- General / events ---
    (f"{BASE}/about-us/", "about-us", "general", "html"),
    (f"{BASE}/placement-cell/", "placement-cell", "general", "html"),
    (f"{BASE}/student-corner/rules-and-regulation/", "student-rules", "general", "html"),
    (f"{BASE}/events/", "events-page", "events", "html"),
]
