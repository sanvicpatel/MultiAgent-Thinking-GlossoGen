# Analysis

Reads the study's saved results and asks what they support. Nothing here plays
runs or scores them.

## Files

- `build_calls_csv.py` — rebuilds `protocol_agreement_calls.csv` from the
  `score.json` files on the Modal results volume, one row per judge call, and
  joins transcript size and event count from the repository's event logs.
- `protocol_agreement_calls.csv` — 81 judge calls over 27 runs and 7 arms.
  Cross-checked row by row against the table in `RESULTS.md`.
- `agreement_analysis.py` — the analysis functions, importable so the numbers
  can be verified outside Jupyter.
- `protocol_agreement_eda.ipynb` — the write-up, committed with its outputs.

## Running it

The dependencies are deliberately separate from the repository's
`requirements.txt`, since the evaluation image should not grow a plotting stack:

```sh
uv run --no-project --python 3.12 --with-requirements analysis/requirements.txt \
  --with jupyter jupyter lab
```

To regenerate the CSV after more judging lands, run the three `collect --out`
passes the script expects, then `build_calls_csv.py`. To re-execute the
notebook headlessly:

```sh
cd analysis && uv run --no-project --python 3.12 --with-requirements requirements.txt \
  --with nbconvert --with ipykernel jupyter nbconvert --to notebook --execute --inplace \
  protocol_agreement_eda.ipynb
```

## The short version

Only 23 per cent of score variance is between arms. Seed-to-seed variation
within an arm is the largest single term at 47 per cent, larger than the judge's
self-disagreement at 30 per cent. Every seed-wise 95 per cent interval overlaps
every other except `tight_on` against `generous_on`. The arm ordering is
therefore not reportable, and the fix is more seeds per arm rather than more
judge trials per run.
