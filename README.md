# Questionnaire Scoring Engine

A beginner-friendly Python project for scoring a user-defined questionnaire. The included questionnaire is a starter template, not a study or clinical scale.

## Customize the questionnaire

Open `data/questionnaire.json` and edit the title, response labels, item text, and subscales. The starter file has one placeholder item so the program can run before you add your own content. Keep at least one item and one subscale, and make sure every item's `subscale` matches a key in `subscales`.

Each item needs a unique `id`, a `text`, and a `subscale`. To reverse-score an item, add `"reverse_scored": true` to that item. The program reverses scores using the configured minimum and maximum values.

## Run it

From the project folder, install dependencies and start the program:

```powershell
python -m pip install -r requirements.txt
python clinic_02.py
```

Run the scoring checks with:

```powershell
python test_scoring.py
```

## CSV responses

`data/responses.csv` stores raw responses for multiple respondents. The first row contains the required column names; each following row is one respondent. Add one `item_<id>` column for every item in `questionnaire.json`.

For the starter template, the format is:

```csv
respondent_id,item_1
P01,3
```

Use anonymous IDs and fictional practice data. The interactive answer is saved in `data/score_report.txt`; it is not automatically appended to `responses.csv`.

## Project files

- `clinic_02.py` — main program and file workflow.
- `scoring.py` — answer parsing, validation, reverse scoring, and score calculations.
- `questionnaire.py` — a small class that keeps questionnaire settings together.
- `data/questionnaire.json` — editable questionnaire template.
- `data/responses.csv` — CSV template for raw responses.
- `data/scores.csv` — generated score table.
- `data/score_distribution.png` — generated chart.
- `test_scoring.py` — basic checks for scoring rules and edge cases.
- `requirements.txt` — NumPy and Matplotlib dependencies.

## Scope and limitations

This is a learning project. It does not validate questionnaire reliability or validity and must not be used for clinical diagnosis or interpretation. Replace the template with an appropriate questionnaire and scoring rules before any research use.