# prompt-craft Evals

Lightweight, zero-dependency datasets for verifying **skill routing accuracy** and **output contract adherence** whenever you edit a skill or test a new model.

## Files

- [`triggers.jsonl`](triggers.jsonl) — 34 prompts covering all 8 skills:
  - `positive`: prompts that should invoke a specific skill
  - `boundary`: tricky overlap cases (`palette-swap` vs `design-brief`, `prompt-improver` vs `clear-writer` vs `idea-shaper`)
  - `negative`: prompts that must **not** auto-trigger heavy skills (especially `market-fit-check`)
- [`rubrics.jsonl`](rubrics.jsonl) — 16 golden output-contract cases (2 per skill) checking required sections, `[ASSUMED]` / `{{REDACTED}}` markers, word caps, and banned AI-slop phrases.
- [`check_response.py`](check_response.py) — validates the eval datasets in CI and grades any saved model response deterministically.

## Usage

Validate dataset integrity (also runs automatically in `python3 -m unittest discover tests`):

```bash
python3 evals/check_response.py --validate
```

Grade a model's output against a rubric case:

```bash
python3 evals/check_response.py --case rubric-cw-01 path/to/response.txt
```

Or pipe directly:

```bash
cat response.txt | python3 evals/check_response.py --case rubric-pi-02
```
