"""Scoring and answer validation functions for the practice questionnaire."""


def parse_answer(answer_text):
    """Convert answer text to an integer, or return None if it is not an integer."""
    try:
        return int(answer_text)
    except ValueError:
        return None


def validate_answer(answer_number, min_answer, max_answer):
    """Raise ValueError when an answer is outside the allowed range."""
    if not min_answer <= answer_number <= max_answer:
        raise ValueError(
            f"That number is outside the allowed range. Enter {min_answer} to {max_answer}."
        )


def reverse_score(answer_number, min_answer, max_answer):
    """Return the reverse-coded value for an answer in the given range."""
    validate_answer(answer_number, min_answer, max_answer)
    return min_answer + max_answer - answer_number


def apply_reverse_scoring(answers, reverse_items, min_answer, max_answer):
    """Return a copy of answers with selected items reverse-scored."""
    scored_answers = answers.copy()
    for item_id in reverse_items:
        scored_answers[item_id] = reverse_score(
            scored_answers[item_id], min_answer, max_answer
        )
    return scored_answers


def calculate_total(answers):
    """Return the sum of the answer values in a dictionary."""
    total_score = 0
    for answer_number in answers.values():
        total_score = total_score + answer_number
    return total_score


def calculate_subscale_scores(answers, subscales):
    """Return the total score for each subscale."""
    subscale_scores = {}
    for subscale_name in subscales:
        subscale_total = 0
        for item_id in subscales[subscale_name]:
            subscale_total = subscale_total + answers[item_id]
        subscale_scores[subscale_name] = subscale_total
    return subscale_scores
