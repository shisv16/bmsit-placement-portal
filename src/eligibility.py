"""Reusable eligibility rules independent of Streamlit rendering."""

from __future__ import annotations

from typing import Any

from src.validators import is_eligible


def explain_eligibility(student_cgpa: float, min_cgpa: float) -> dict[str, Any]:
    """Return the eligibility result and a human-readable explanation."""
    eligible = is_eligible(student_cgpa, min_cgpa)
    if eligible:
        reason = (
            f"CGPA {float(student_cgpa):.2f} meets the minimum requirement of "
            f"{float(min_cgpa):.2f}."
        )
    else:
        reason = (
            f"CGPA {float(student_cgpa):.2f} is below the minimum requirement of "
            f"{float(min_cgpa):.2f}."
        )
    return {
        "eligible": eligible,
        "student_cgpa": float(student_cgpa),
        "required_cgpa": float(min_cgpa),
        "result": "Eligible" if eligible else "Not eligible",
        "explanation": reason,
    }
