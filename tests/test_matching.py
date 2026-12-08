from backend.utils.matching import fuzzy_match_keywords, normalize_skill


def test_aliases_are_normalised():
    assert normalize_skill(" ReactJS ") == "react"
    assert normalize_skill("sklearn") == normalize_skill("scikit-learn") == "scikit learn"
    assert normalize_skill("Postgres") == "postgresql"
    assert normalize_skill("Rust") == "rust"  # unknown skills stay as they are


def test_exact_and_alias_matches():
    result = fuzzy_match_keywords(["Python", "React.js", "Node"], ["python", "react", "node.js"])
    assert result["missing"] == []
    assert sorted(result["matched"]) == ["node.js", "python", "react"]


def test_missing_skills_are_reported():
    result = fuzzy_match_keywords(["Python", "SQL"], ["Python", "Kubernetes", "Docker"])
    assert "Python" in result["matched"]
    assert set(result["missing"]) == {"Kubernetes", "Docker"}


def test_small_typos_still_match():
    result = fuzzy_match_keywords(["machine learning"], ["machine-learning"])
    assert result["matched"] == ["machine-learning"]


def test_empty_resume_matches_nothing():
    result = fuzzy_match_keywords([], ["python"])
    assert result == {"matched": [], "missing": ["python"]}
