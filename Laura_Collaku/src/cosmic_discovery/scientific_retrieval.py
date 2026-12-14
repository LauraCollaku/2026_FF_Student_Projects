"""Precision-oriented scientific lesson retrieval."""

import re
import math

from collections import Counter

from .textbook_curriculum_v5 import (
    enrich_references,
    load_lessons,
    LIBRARY
)


STOP_WORDS = frozenset("""
a an the and or of in on at to for from with
by is are was were be been being it its this
that these those as can could would should
do does did how what why when where which
explain describe tell me about please
between into through using use
""".split())


SYNONYMS = {
    "stars": "star",
    "stellar": "star",
    "galaxies": "galaxy",
    "galactic": "galaxy",
    "nebulae": "nebula",
    "nebular": "nebula",
    "photons": "photon",
    "electrons": "electron",
    "ions": "ion",
    "neutrinos": "neutrino",
    "oscillations": "oscillation",
    "flavor": "flavour",
    "ionized": "ionization",
    "ionised": "ionization",
    "ionisation": "ionization",
    "discs": "disk",
    "disc": "disk",
    "disks": "disk",
    "colour": "color",
    "mergers": "merger",
    "waves": "wave",
    "spectra": "spectrum",
    "fields": "field"
}


def scientific_tokens(text):

    words = re.findall(
        r"[a-z0-9]+",
        text.casefold()
    )

    return {
        SYNONYMS.get(word, word)
        for word in words
        if word not in STOP_WORDS
    }


def retrieve_scientific_lessons(
    question,
    *,
    associated_lesson_ids=(),
    limit=5
):

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Invalid question.")

    if type(limit) is not int or not 1 <= limit <= 12:
        raise ValueError("Invalid retrieval limit.")

    query = scientific_tokens(question)

    if not query:
        return []

    lessons = load_lessons(LIBRARY)

    associated = set(associated_lesson_ids)

    index = []

    document_frequency = Counter()

    for lesson in lessons:

        keywords = scientific_tokens(
            " ".join(lesson["keywords"])
        )

        title = scientific_tokens(
            lesson["title"]
        )

        document_frequency.update(
            keywords | title
        )

        index.append(
            (lesson, keywords, title)
        )

    matches = []

    for lesson, keywords, title in index:

        matched_keywords = query & keywords

        matched_title = query & title

        matched = matched_keywords | matched_title

        if not matched:
            continue

        def weight(word):

            return 1 + math.log(
                (len(lessons) + 1)
                / (document_frequency[word] + 1)
            )

        score = (
            3 * sum(
                weight(word)
                for word in matched_keywords
            )
            + 2 * sum(
                weight(word)
                for word in matched_title
            )
        )

        matches.append({
            **lesson,
            "retrieval_score": score,
            "matched_keywords": sorted(matched_keywords),
            "matched_title_terms": sorted(matched_title),
            "matched_scientific_terms": sorted(matched),
            "associated_with_current_object":
                lesson["lesson_id"] in associated
        })

    if not matches:
        return []

    strongest = max(
        item["retrieval_score"]
        for item in matches
    )

    # Reject weak matches before applying
    # the astronomical-context preference.

    matches = [
        item for item in matches
        if item["retrieval_score"] >= strongest * 0.30
    ]

    for item in matches:

        item["contextual_relevance_score"] = (
            item["retrieval_score"]
            * (
                1.15
                if item["associated_with_current_object"]
                else 1.0
            )
        )

    matches.sort(
        key=lambda item: (
            -item["contextual_relevance_score"],
            item["lesson_id"]
        )
    )

    return enrich_references(matches[:limit])
