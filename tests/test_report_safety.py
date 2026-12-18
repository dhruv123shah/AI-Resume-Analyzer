"""Text from a resume, a job post or the AI must never be able to inject HTML into a report."""
from backend.services.report_generator import generate_html_reports


def test_reports_escape_untrusted_text():
    payload = {
        "ats_score": 70,
        "interpretation": "Good match",
        "component_scores": {"formatting": 80},
        "strengths": [],
        "detailed_feedback": [],
        "jd_match_analysis": {
            "match_percentage": 66,
            "semantic_similarity": 0.7,
            "matched_keywords": [],
            "missing_keywords": ["Docker <script>alert(1)</script>"],
            "skills_gap": [],
        },
        "skill_validation_details": {},
    }
    reports = generate_html_reports(payload)
    joined = "".join(reports.values())
    assert "<script>alert(1)</script>" not in joined
    assert "&lt;script&gt;" in joined
