import re
from typing import Dict, List

from rapidfuzz import fuzz, process

SKILL_ALIASES: Dict[str, str] = {
    'reactjs':       'react',
    'react.js':      'react',
    'angularjs':     'angular',
    'vuejs':         'vue',
    'vue.js':        'vue',
    'nextjs':        'next.js',
    'nodejs':        'node.js',
    'node':          'node.js',
    'expressjs':     'express',
    'express.js':    'express',
    'springboot':    'spring boot',
    'golang':        'go',
    'ml':            'machine learning',
    'ai':            'artificial intelligence',
    'nlp':           'natural language processing',
    'cv':            'computer vision',
    'k8s':           'kubernetes',
    'sklearn':       'scikit-learn',
    'postgres':      'postgresql',
    'dotnet':        '.net',
    'tailwindcss':   'tailwind',
    'amazon web services': 'aws',
    'google cloud':  'gcp',
    'pyspark':       'spark',
    'huggingface':   'hugging face',
}


_SEPARATORS_RE = re.compile(r'[\s_-]+')


def _clean(text: str) -> str:
    # "Machine-Learning", "machine_learning" and "machine  learning" all become "machine learning"
    return _SEPARATORS_RE.sub(' ', text.strip().lower()).strip()


def normalize_skill(skill: str) -> str:
    cleaned = _clean(skill)
    return _clean(SKILL_ALIASES.get(cleaned, cleaned))


def fuzzy_match_keywords(
    resume_keywords: List[str],
    jd_keywords: List[str],
    threshold: int = 80,
) -> Dict[str, List[str]]:
    resume_normalized = {normalize_skill(kw): kw for kw in resume_keywords}
    resume_canon_list = list(resume_normalized.keys())
    jd_normalized     = {normalize_skill(kw): kw for kw in jd_keywords}

    matched_jd_originals = []
    missing_jd_originals = []

    for jd_canon, jd_original in jd_normalized.items():
        # 1. Exact canonical match
        if jd_canon in resume_normalized:
            matched_jd_originals.append(jd_original)
            continue

        # 2. Fuzzy match against all resume canonical names in C++
        if resume_canon_list and process.extractOne(
            jd_canon,
            resume_canon_list,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold,
        ) is not None:
            matched_jd_originals.append(jd_original)
        else:
            missing_jd_originals.append(jd_original)

    return {
        'matched': sorted(matched_jd_originals),
        'missing': missing_jd_originals,
    }
