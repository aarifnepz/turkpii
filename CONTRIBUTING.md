# Contributing

Thanks for helping! Bug reports, missed or wrong detections, new detectors and
documentation fixes are all welcome.

## Set up

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Before you open a pull request

```bash
pytest                       # tests and doctests
ruff check . && ruff format --check .
mypy
```

CI runs the same commands on Python 3.10 to 3.13.

## Test data: made up only

Never put real names, ID numbers, phone numbers, e-mail addresses or IBANs in
tests, issues or examples.

- Build valid TCKNs and IBANs from the checksum rules with the helpers in
  `tests/conftest.py` (`make_tckn`, `make_tr_iban`).
- Use `0532 000 00 00` style phone numbers, `example.com` / `ornek.com.tr`
  domains and common names such as "Ahmet Yılmaz".

## Reporting a missed or wrong detection

Please include a short made-up sentence that shows the problem, what you
expected and what you got, and the `names=` mode you used.

## Name lists

Please do not add names one by one, and never use a list that was made from a
data leak. Check the source first: the citizen database that was leaked in 2016
has 49,611,709 records, and some name lists online are built from that many
people. For a name that is missed, a new context rule usually helps more than a
new entry.

## Adding a detector

1. Add it under `src/turkpii/detectors/` with an `entity_type` and a
   `detect(text) -> list[Entity]` method. Return offsets into the original text.
2. If it needs a new entity type, add it to `EntityType`, `PRIORITY` in
   `entities.py` and the label tables in `masking.py`.
3. Add valid and invalid examples to the tests.
4. Document it in the README table and `CHANGELOG.md`.
