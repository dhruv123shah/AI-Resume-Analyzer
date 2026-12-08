import pytest

from backend.services import ats_scorer as s

GOOD_RESUME = {
    "experience": [{"job_title": "Software Developer", "description": "Built REST APIs used by 5,000 users"}],
    "education": [{"degree": "B.Sc. Computer Science", "institution": "University of Manitoba"}],
    "skills": ["python", "sql", "react", "docker", "git", "aws"],
    "professional_summary": "Developer who builds data-driven web apps.",
    "projects": [{"name": "Resume Analyzer"}],
}
GOOD_TEXT = "\n".join(
    ["- Built REST APIs used by 5,000 users", "- Improved load time by 40%", "- Saved $2k per month"] * 4
)


@pytest.mark.parametrize(
    "value, expected",
    [(16, 5.0), (12, 4.0), (5, 3.0), (1, 1.0), (0, 0.0)],
)
def test_tier_score_picks_the_first_tier_reached(value, expected):
    tiers = [(15, 5.0), (10, 4.0), (5, 3.0), (3, 2.0), (1, 1.0)]
    assert s._tier_score(value, tiers) == expected


def test_formatting_score_rewards_a_complete_resume():
    full = s._calc_formatting_score(GOOD_RESUME, GOOD_TEXT)
    empty = s._calc_formatting_score({}, "")
    assert 0 <= empty < full <= 20


def test_keywords_score_uses_job_description_matches():
    keywords = ["python", "sql", "react", "docker", "git", "aws", "api", "rest", "testing", "linux"]
    with_match = s._calc_keywords_score(keywords, GOOD_RESUME["skills"], jd_keywords=["python", "sql", "react"])
    no_match = s._calc_keywords_score(keywords, GOOD_RESUME["skills"], jd_keywords=["cobol", "fortran", "pascal"])
    assert with_match > no_match
    assert with_match <= 25


def test_content_score_counts_numbers_and_action_verbs():
    strong = s._calc_content_score(GOOD_TEXT, ["built", "improved", "saved"] * 5, {"penalty_applied": 0})
    weak = s._calc_content_score("Responsible for tasks.", [], {"penalty_applied": 10})
    assert weak < strong <= 25


def test_ats_score_drops_with_table_characters_and_location_penalty():
    clean = s._calc_ats_compatibility_score(GOOD_TEXT, {"penalty_applied": 0}, GOOD_RESUME)
    messy_text = GOOD_TEXT + "║" * 25
    messy = s._calc_ats_compatibility_score(messy_text, {"penalty_applied": 3}, GOOD_RESUME)
    assert 0 <= messy < clean <= 15


@pytest.mark.parametrize(
    "score, word",
    [(95, "Excellent"), (85, "Great"), (72, "Good"), (65, "Fair"), (55, "Below Average"), (10, "Poor")],
)
def test_score_interpretation(score, word):
    assert s._generate_score_interpretation(score).startswith(word)
