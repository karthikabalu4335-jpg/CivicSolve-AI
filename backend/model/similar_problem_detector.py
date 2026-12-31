import re
from database.db import get_db_connection


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "in", "on", "at", "to", "of", "for", "and",
    "our", "their", "this", "that", "there",
    "we", "they", "it", "with", "from"
}


def get_words(text):
    words = set(re.findall(r"\b[a-zA-Z]+\b", text.lower()))
    return words - STOP_WORDS


def find_similar_problems(title, description):

    new_problem_words = get_words(title + " " + description)

    if not new_problem_words:
        return []

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT id, title, description, category, status
            FROM problems
            """
        ).fetchall()

    finally:
        connection.close()

    similar_problems = []

    for row in rows:

        existing_text = (
            (row["title"] or "") + " " +
            (row["description"] or "")
        )

        existing_words = get_words(existing_text)

        if not existing_words:
            continue

        common_words = new_problem_words.intersection(existing_words)

        if not common_words:
            continue

        all_words_count = len(
            new_problem_words.union(existing_words)
        )

        similarity = (
            len(common_words) / all_words_count
        ) * 100

        if similarity >= 20:
            similar_problems.append({
                "id": row["id"],
                "title": row["title"],
                "category": row["category"],
                "status": row["status"],
                "similarity": round(similarity, 2)
            })

    similar_problems.sort(
        key=lambda problem: problem["similarity"],
        reverse=True
    )

    return similar_problems[:5]