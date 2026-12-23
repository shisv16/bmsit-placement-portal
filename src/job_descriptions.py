"""Professional job descriptions for campus recruitment roles."""

from __future__ import annotations


def build_job_description(
    company_name: str,
    job_role: str,
    package_lpa: float,
    min_cgpa: float,
    location: str = "Bengaluru / Hybrid",
) -> str:
    """Return a complete role description for a campus drive or listing."""
    role = job_role.strip()
    company = company_name.strip()
    if "Graduate" in role:
        focus = (
            "Join a structured graduate program covering software delivery, "
            "business operations, and client-facing engineering work."
        )
        responsibilities = (
            "Support product and engineering teams, complete assigned modules, "
            "document work clearly, and participate in training assessments."
        )
    elif "Associate" in role:
        focus = (
            "Contribute to production systems under senior guidance and grow into "
            "an independent engineer on live customer or internal platforms."
        )
        responsibilities = (
            "Implement features, write tests, investigate defects, and collaborate "
            "with product, QA, and operations teams."
        )
    else:
        focus = (
            "Design and deliver reliable software for high-impact products used by "
            "customers, traders, or enterprise teams."
        )
        responsibilities = (
            "Own assigned features end to end, review code, improve system quality, "
            "and work with cross-functional stakeholders."
        )

    return (
        f"{company} is hiring {'an' if role[:1].lower() in 'aeiou' else 'a'} {role} "
        f"through the BMSIT&M Training and Placement Cell.\n\n"
        f"Role overview: {focus}\n\n"
        f"Key responsibilities: {responsibilities}\n\n"
        "Required skills: programming fundamentals, data structures, problem solving, "
        "clear communication, and the ability to work in a campus-to-corporate environment.\n\n"
        f"Eligibility: CGPA {float(min_cgpa):.2f} or above, no active backlogs as per company policy.\n"
        f"Compensation: {float(package_lpa):.2f} LPA CTC.\n"
        f"Location: {location}.\n"
        "Selection process: resume shortlisting, online assessment or technical interview, "
        "and HR discussion as scheduled by the placement cell."
    )
