#!/usr/bin/env python3
"""The programme map: one place that knows every course, week and credit.

Imported by tools/make_programme.py, tools/make_calendar.py, tools/make_index.py
and tools/check_course.py. If a course moves, change it here and regenerate.

Nothing in this file teaches; it only schedules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

# Week 1 starts on the Monday the learner begins. Change this and every date moves.
START = date(2026, 11, 23)
WEEKS = 122


@dataclass(frozen=True)
class Course:
    code: str
    slug: str
    title: str
    term: int
    w0: int              # first teaching week
    w1: int              # last teaching week
    credits: int
    pages: int           # target book length, not a measurement
    labs: int
    certs: tuple[str, ...] = ()
    capstone: bool = False
    kind: str = "core"   # core | maths | spine | lab

    @property
    def folder(self) -> str:
        return f"{self.code.lower()}-{self.slug}"

    @property
    def weeks(self) -> str:
        return f"{self.w0}" if self.w0 == self.w1 else f"{self.w0}–{self.w1}"

    @property
    def hours(self) -> int:
        return (self.w1 - self.w0 + 1) * 15


@dataclass(frozen=True)
class Term:
    n: int
    name: str
    w0: int
    w1: int
    blurb: str
    gate: str


TERMS: tuple[Term, ...] = (
    Term(1, "Foundations", 1, 20,
         "How a computer, a network and a program actually work, from nothing.",
         "freeCodeCamp Scientific Computing with Python; CS50x through week 5"),
    Term(2, "Software craft", 21, 42,
         "Build a tested full-stack application and learn why every piece exists.",
         "freeCodeCamp Responsive Web Design, JavaScript Algorithms, Back End & APIs; CS50x"),
    Term(3, "Product and platform", 43, 62,
         "Ship to a real customer under real constraints: mobile, integrations, design.",
         "freeCodeCamp Front End Libraries and Data Visualization; two Microsoft Applied Skills"),
    Term(4, "Infrastructure", 63, 84,
         "Deploy it, observe it, secure it, and stay awake when it breaks.",
         "LFS101; Cisco Networking Basics; AWS Skill Builder badges and Cloud Quest"),
    Term(5, "Data and AI", 85, 104,
         "Pipelines, retrieval, evaluation and the dashboards that tell the truth.",
         "Kaggle Learn certificates; Microsoft AI Applied Skills; AI-900 at 50%"),
    Term(6, "Client delivery", 105, 122,
         "Scope it, price it, run the engagement, then get hired.",
         "CS50 SQL; interview loop passed at 70%"),
)

COURSES: tuple[Course, ...] = (
    # ---- Term 1: Foundations ------------------------------------------------
    Course("FDE-100", "introduction-to-fde", "Introduction to Forward Deployed Engineering",
           1, 1, 3, 2, 70, 3),
    Course("FDE-105", "tools-of-the-trade", "Tools of the Trade: Unix, Git, Editors",
           1, 4, 6, 2, 90, 4, ("Cisco Python Essentials 1",)),
    Course("FDE-110", "computing-foundations", "Computing Foundations: hardware, OS, networks, web",
           1, 4, 8, 3, 110, 5, ("Cisco Networking Basics",)),
    Course("FDE-120", "programming-i-python", "Programming I: Python",
           1, 6, 14, 4, 120, 8, ("freeCodeCamp Scientific Computing with Python", "CS50P")),
    Course("FDE-130", "programming-ii-dsa", "Programming II: Data Structures & Algorithms",
           1, 14, 20, 4, 110, 8, ("CS50x",)),
    Course("FDE-140", "mathematics-i", "Mathematics I: discrete maths and complexity",
           1, 8, 20, 3, 100, 6, (), False, "maths"),

    # ---- Term 2: Software craft --------------------------------------------
    Course("FDE-200", "web-fundamentals", "Web Fundamentals: HTML, CSS, JavaScript",
           2, 21, 26, 3, 110, 8, ("freeCodeCamp Responsive Web Design",)),
    Course("FDE-205", "typescript-in-depth", "TypeScript in Depth",
           2, 24, 27, 2, 90, 5),
    Course("FDE-210", "frontend-engineering", "Frontend Engineering: React",
           2, 27, 33, 4, 120, 8, ("freeCodeCamp JavaScript Algorithms & Data Structures",)),
    Course("FDE-215", "backend-engineering", "Backend Engineering: FastAPI",
           2, 30, 37, 4, 120, 8, ("freeCodeCamp Back End Development & APIs",)),
    Course("FDE-220", "databases-and-sql", "Databases & SQL",
           2, 33, 38, 3, 110, 7),
    Course("FDE-225", "testing-and-quality", "Testing & Quality Engineering",
           2, 36, 42, 3, 100, 6),
    Course("FDE-230", "engineering-practice", "Engineering Practice: review, CI, docs",
           2, 38, 42, 2, 80, 4),
    Course("FDE-240", "mathematics-ii", "Mathematics II: probability and linear algebra",
           2, 28, 42, 2, 90, 5, (), False, "maths"),

    # ---- Term 3: Product and platform --------------------------------------
    Course("FDE-300", "technical-communication", "Technical Communication & Documentation",
           3, 43, 45, 2, 80, 4),
    Course("FDE-305", "integrations", "Integrations: auth, webhooks, queues, third parties",
           3, 44, 49, 3, 110, 6),
    Course("FDE-310", "accessibility-and-performance", "Accessibility & Performance",
           3, 47, 50, 2, 80, 4),
    Course("FDE-315", "mobile-delivery", "Mobile Delivery: React Native and Expo",
           3, 50, 55, 3, 100, 5),
    Course("FDE-320", "system-design-i", "System Design I",
           3, 53, 57, 3, 110, 5),
    Course("FDE-325", "product-discovery", "Product Discovery & Scoping",
           3, 56, 60, 3, 90, 4),
    Course("FDE-330", "ai-assisted-engineering", "AI-Assisted Engineering",
           3, 58, 62, 2, 70, 3),

    # ---- Term 4: Infrastructure --------------------------------------------
    Course("FDE-400", "linux-networking-cloud", "Linux, Networking & Cloud",
           4, 63, 68, 3, 110, 7, ("LFS101", "AWS Skill Builder badges")),
    Course("FDE-405", "containers-and-cicd", "Containers & CI/CD",
           4, 67, 72, 3, 110, 6, ("AWS Cloud Practitioner (if eligible)",)),
    Course("FDE-410", "iac-and-observability", "Infrastructure as Code & Observability",
           4, 71, 76, 3, 100, 6),
    Course("FDE-415", "kubernetes-operations", "Kubernetes Operations",
           4, 75, 80, 3, 100, 6),
    Course("FDE-420", "support-engineering", "Support Engineering",
           4, 78, 81, 2, 80, 4),
    Course("FDE-425", "security-engineering", "Security Engineering",
           4, 79, 83, 3, 110, 6),
    Course("FDE-430", "deployment-lab-i", "Deployment Lab I",
           4, 81, 84, 2, 60, 2, (), False, "lab"),

    # ---- Term 5: Data and AI ------------------------------------------------
    Course("FDE-500", "data-engineering", "Data Engineering",
           5, 85, 91, 3, 110, 6, ("Kaggle: Python, Pandas",)),
    Course("FDE-505", "analytics-engineering", "Analytics Engineering: dbt",
           5, 89, 94, 3, 90, 5),
    Course("FDE-510", "applied-ml-llms", "Applied ML & LLMs",
           5, 92, 98, 3, 110, 6, ("Microsoft AI Applied Skills", "Kaggle: Intro to ML")),
    Course("FDE-515", "retrieval-evaluation-agents", "Retrieval, Evaluation & Agents",
           5, 96, 101, 3, 110, 6),
    Course("FDE-520", "dashboards", "Dashboards & Data Visualisation",
           5, 99, 102, 2, 80, 4),
    Course("FDE-525", "data-quality", "Data Quality & Governance",
           5, 100, 104, 2, 80, 4),
    Course("FDE-530", "ai-cost-latency-safety", "AI Cost, Latency & Safety",
           5, 101, 104, 2, 80, 4),

    # ---- Term 6: Client delivery -------------------------------------------
    Course("FDE-600", "deployment-lab-ii", "Deployment Lab II: incidents and on-call",
           6, 105, 108, 2, 60, 2, (), False, "lab"),
    Course("FDE-605", "client-security-compliance", "Client Security & Compliance",
           6, 106, 110, 2, 80, 4),
    Course("FDE-610", "pricing-proposals", "Pricing, Proposals & Contracts",
           6, 108, 112, 2, 80, 4),
    Course("FDE-615", "freelance-delivery", "Freelance Delivery Lab",
           6, 113, 118, 3, 50, 2, (), True, "lab"),
    Course("FDE-620", "capstone-engagement", "Capstone Engagement",
           6, 110, 117, 4, 40, 0, (), True),
    Course("FDE-630", "interview-practicum", "Interview Practicum",
           6, 115, 119, 3, 100, 12),
    Course("FDE-640", "career-operations", "Career Operations",
           6, 117, 122, 2, 80, 5),
)

BY_CODE = {c.code: c for c in COURSES}


# --------------------------------------------------------------------------
# derived facts
# --------------------------------------------------------------------------

def week_start(week: int) -> date:
    return START + timedelta(days=7 * (week - 1))


def week_range(week: int) -> str:
    a = week_start(week)
    b = a + timedelta(days=6)
    return f"{a.day} {a:%b} – {b.day} {b:%b %Y}"


def term_of_week(week: int) -> Term:
    for t in TERMS:
        if t.w0 <= week <= t.w1:
            return t
    return TERMS[-1]


def courses_in_week(week: int) -> list[Course]:
    return [c for c in COURSES if c.w0 <= week <= c.w1]


def term_courses(term: int) -> list[Course]:
    return [c for c in COURSES if c.term == term]


def totals() -> dict:
    book_pages = sum(c.pages for c in COURSES)
    labs = sum(c.labs for c in COURSES)
    return {
        "courses": len(COURSES),
        "credits": sum(c.credits for c in COURSES),
        "book_pages": book_pages,
        "labs": labs,
        "lab_pages": labs * 6,          # ~6 pp per lab including rubric and hints
        "exam_pages": len(COURSES) * 16,
        "weeks": WEEKS,
        "hours": WEEKS * 15,
    }


def end_date() -> date:
    return week_start(WEEKS) + timedelta(days=6)
