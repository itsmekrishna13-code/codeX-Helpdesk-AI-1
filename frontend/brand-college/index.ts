// College branding content, taken from the college's public website structure.
// This folder is EXCLUDED from `npm run check:anon` and must be deleted for an anonymous submission.
import type { Brand, BrandLink } from "@/lib/brand";

const SITE = "https://bkbck.edu.in";
const l = (label: string, path: string): BrandLink => ({ label, href: path.startsWith("http") ? path : `${SITE}${path}` });

export const collegeBrand: Brand = {
  mode: "college",
  name: "B. K. Birla College of Arts, Science & Commerce, Kalyan",
  shortName: "B. K. Birla College, Kalyan",
  site: SITE,
  tagline: "Engaging, Nurturing, Transforming",
  heroTitle: "Questions about B. K. Birla College? Get answers from the college's own documents.",
  heroBody:
    "The Smart Student Helpdesk answers questions on admissions, fees, examinations, timetables and notices, shows the source of every answer, and replies in your language.",
  topLinks: [
    l("Faculty", "https://cims.mastersofterp.in/"),
    l("Student", "https://cimsstudentnewui.mastersofterp.in/"),
  ],
  applyLink: l("Apply Now", "/apply-now/"),
  nav: [
    {
      label: "About Us",
      href: `${SITE}/about-us/`,
      children: [
        l("Vision & Mission", "/vision-mission/"),
        l("Leadership Speaks", "/leadership-speaks/"),
        l("Academic Leadership", "/academic_leadership/"),
        l("Eco Sensitive Campus", "/eco-sensitive-campus/"),
        l("Governing Council Members", "/governing-council-members/"),
        l("Governing Body", "/governing-body/"),
        l("Quality Policy", "/quality-policy/"),
        l("Organization Charts", "/organization-charts/"),
      ],
    },
    {
      label: "Academics",
      href: `${SITE}/arts/`,
      children: [
        l("Arts", "/arts/"),
        l("Commerce", "/commerce/"),
        l("Science", "/science/"),
        l("Technology", "/technology/"),
        l("Management", "/management/"),
        l("New Age Programs", "/new-age-programs/"),
        l("Junior College: Arts", "/junior-college-arts/"),
        l("Junior College: Commerce", "/junior-college-commerce/"),
        l("Junior College: Science", "/junior-college-science/"),
        l("Fees Structure", "/wp-content/uploads/2026/06/Fees-Structure.pdf"),
      ],
    },
    {
      label: "Admission",
      href: `${SITE}/admission/general-information/`,
      children: [
        l("General Information", "/admission/general-information/"),
        l("Admission Process", "/wp-content/uploads/2026/04/Admission_Process.pdf"),
        l("Rules & Regulations for Cancellation", "/admission/rules-regulations-for-cancellation/"),
        l("Junior College Admission Registration", "/junior-college-admission-registration/"),
        l("Degree College Admission Registration", "https://enrollonline.co.in/registration/apply/bkbc"),
      ],
    },
    {
      label: "Examination",
      href: `${SITE}/examination/exam-timetable/`,
      children: [
        l("Board of Examination", "/examination/board-of-examination/"),
        l("Exam Timetable", "/examination/exam-timetable/"),
        l("Circular Notifications", "/examination/circular-notifications/"),
        l("Examination Manual (NEP 2020)", "/wp-content/uploads/2026/07/Examination-Manual-Under-NEP-2020.pdf"),
        l("Admit Card", "/examination/admit-card/"),
        l("Results: Degree College", "/examination/results-degree-college/"),
        l("Rules & Regulations", "/examination/rules-regulations/"),
      ],
    },
    {
      label: "Student Corner",
      href: `${SITE}/student-corner/rules-and-regulation/`,
      children: [
        l("Rules and Regulations", "/student-corner/rules-and-regulation/"),
        l("Scholarships & Endowment Prizes", "/student-corner/scholarships-endowment-prizes/"),
        l("Student Achievers", "/student-corner/student-achievers/"),
        l("Student Council", "/student-corner/student-council/"),
        l("Mentor Mentee Handbook", "/wp-content/uploads/2026/02/BKBCK-Mentor-Mentee-Handbook.pdf"),
        l("NCC", "/student-corner/co-curricular/ncc/"),
        l("National Service Scheme (NSS)", "/student-corner/co-curricular/nss/"),
        l("Sports", "/student-corner/co-curricular/sports/"),
      ],
    },
    {
      label: "Knowledge Hub",
      href: `${SITE}/about-library/`,
      children: [
        l("About Library", "/about-library/"),
        l("Library Infrastructure", "/library-infrastructure/"),
        l("Research Projects", "/projects/"),
        l("Publications", "/publications/"),
        l("Department-Wise Research Data", "/research/department-wise-research-data/"),
      ],
    },
    {
      label: "IQAC & NAAC",
      href: `${SITE}/about-iqac/`,
      children: [
        l("About the IQAC", "/about-iqac/"),
        l("IQAC Member List", "/iqac-naac-member-list/"),
        l("IQAC Annual Reports", "/iqac-annual-reports/"),
        l("Academic Calendars", "/iqac-naac-academic-calendars/"),
        l("Committees and Cells", "/committees-and-cells/"),
        l("About NAAC", "/about-naac/"),
        l("AQAR Lists", "/aqar-lists/"),
      ],
    },
    {
      label: "More",
      href: `${SITE}/placement-cell/`,
      children: [
        l("Placement Cell", "/placement-cell/"),
        l("NIRF Overall", "/nirf-overall/"),
        l("NIRF College", "/nirf-college/"),
        l("Right To Information", "/right-to-information/"),
        l("Extension Services", "/extension-services/"),
      ],
    },
    l("Blog", "/blogs/"),
    l("Contact Us", "/contact-us/"),
  ],
  facts: [
    { value: "1972", label: "Established" },
    { value: "NAAC A++", label: "Accredited" },
    { value: "2023–2033", label: "Autonomous status" },
    { value: "20 acres", label: "Green campus" },
  ],
  quickLinks: [
    { title: "Admissions", body: "Info on applying and eligibility.", href: `${SITE}/admission/general-information/` },
    { title: "Library", body: "Access books, journals and e-resources.", href: `${SITE}/about-library/` },
    { title: "Results", body: "Check your latest exam results.", href: `${SITE}/examination/results-degree-college/` },
    { title: "Student Corner", body: "Announcements and student support.", href: `${SITE}/student-corner/rules-and-regulation/` },
  ],
  overviewTitle: "Inspiring excellence since 1972",
  overview: [
    "B. K. Birla College of Arts, Science & Commerce, Kalyan was established in 1972 and is affiliated with the University of Mumbai. It holds NAAC ‘A++’ accreditation and ISO 9001:2015 certification, and has Autonomous Status for 2023–2033.",
    "The 20-acre green campus offers 33 undergraduate, 34 postgraduate and 9 Ph.D. programmes, along with vocational, diploma and skill-based courses.",
  ],
  footerGroups: [
    {
      title: "About Us",
      links: [l("Overview", "/about-us/"), l("Vision & Mission", "/vision-mission/"), l("Academic Leadership", "/academic_leadership/"), l("Leadership Speaks", "/leadership-speaks/"), l("Governing Body", "/governing-body/"), l("Quality Policy", "/quality-policy/")],
    },
    {
      title: "Admission",
      links: [l("General Information", "/admission/general-information/"), l("Admission Process", "/wp-content/uploads/2026/04/Admission_Process.pdf"), l("Junior College Registration", "/junior-college-admission-registration/"), l("Degree College Registration", "https://enrollonline.co.in/registration/apply/bkbc"), l("Cancellation Rules", "/admission/rules-regulations-for-cancellation/")],
    },
    {
      title: "Academics",
      links: [l("Arts", "/arts/"), l("Commerce", "/commerce/"), l("Science", "/science/"), l("Technology", "/technology/"), l("Management", "/management/"), l("New Age Programs", "/new-age-programs/")],
    },
    {
      title: "Quick Links",
      links: [l("Placement Cell", "/placement-cell/"), l("Contact Us", "/contact-us/"), l("Blogs", "/blogs/"), l("B. K. Birla Institutes", "/birla_institutes/")],
    },
  ],
  social: [
    l("Facebook", "https://www.facebook.com/BKBirlaCollegeKalyan/"),
    l("YouTube", "https://www.youtube.com/channel/UC26FrIRg3TgyAraVOvSIeHQ"),
    l("Instagram", "https://www.instagram.com/bkbirlacollege_kalyan/"),
    l("LinkedIn", "https://in.linkedin.com/school/b-k-birla-college-autonomous-kalyan/"),
  ],
  noticesLink: `${SITE}/notices/`,
  logo: "/brand-college/logo.png",
  slides: [
    { src: "/brand-college/slide-legacy.webp", alt: "Building the future on a proud legacy. An autonomous institution in Kalyan, established in 1972, 54+ years of legacy." },
    { src: "/brand-college/slide-admissions.webp", alt: "Admissions open for UG and PG programs. Shape the future with advanced learning. Apply now.", href: `${SITE}/apply-now/` },
    { src: "/brand-college/slide-programs.webp", alt: "Future ready programs: B.Sc. AI Robotics & Automation, Cybersecurity, Data Science, Computer Science, Information Technology, M.Sc. programmes, B.Com. and M.Com. programmes, Biotechnology and Psychology." },
    { src: "/brand-college/slide-europe.webp", alt: "Study in Europe: twinning master's programme in collaboration with Vistula University, Warsaw, Poland. Admissions open for batch 2026-27: Masters in Accounting and Finance, Masters in Computer Engineering." },
  ],
  overviewImage: { src: "/brand-college/courtyard.webp", alt: "A paved walkway leading to the college building, lined with palms and hedges" },
  gallery: [
    { src: "/brand-college/library.webp", alt: "Rows of library shelves with books", caption: "Library" },
    { src: "/brand-college/fest.webp", alt: "Students performing on stage at the annual cultural fest", caption: "Annual cultural fest" },
    { src: "/brand-college/campus.webp", alt: "The college building with gardens and a lawn", caption: "The campus" },
  ],
};
