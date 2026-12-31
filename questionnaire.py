"""Questionnaire data model for the course project."""

from scoring import (
    apply_reverse_scoring,
    calculate_subscale_scores,
    calculate_total,
    validate_answer,
)


class Questionnaire:
    """Keep the definition and scoring settings for one questionnaire."""

    def __init__(self, definition):
        self.title = definition["title"]
        self.min_answer = definition["min_answer"]
        self.max_answer = definition["max_answer"]
        self.response_options = definition["response_options"]
        self.items = definition["items"]
        self.subscales = definition["subscales"]
        self.reverse_items = []
        for item in self.items:
            if item.get("reverse_scored", False):
                self.reverse_items.append(item["id"])

    def validate_answer(self, answer_number):
        """Check one response using this questionnaire's answer range."""
        validate_answer(answer_number, self.min_answer, self.max_answer)

    def score_answers(self, answers):
        """Return reverse-scored answers, total score, and subscale scores."""
        scored_answers = apply_reverse_scoring(
            answers, self.reverse_items, self.min_answer, self.max_answer
        )
        total_score = calculate_total(scored_answers)
        subscale_scores = calculate_subscale_scores(scored_answers, self.subscales)
        return scored_answers, total_score, subscale_scores

    def __str__(self):
        """Return a short, readable description of this questionnaire."""
        return (
            f"{self.title} ({len(self.items)} items, "
            f"answers {self.min_answer} to {self.max_answer})"
        )
