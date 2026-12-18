![The code ran. The answer was wrong: 5.25 before the review, 0.59 after](../assets/banner-code-review.png)

# Code review sample

![Python](../assets/badges/python-9b1233.svg) ![SQLite](../assets/badges/sqlite-9b1233.svg) ![Security](../assets/badges/security-9b1233.svg) ![pytest](../assets/badges/pytest-9b1233.svg)

What I deliver when I review code: a short written report in order of priority, the fixed code, and tests that prove each finding.

![Seven findings in order of priority](../assets/code-review-sample.png)

- [`REVIEW.md`](REVIEW.md): the report
- [`before/sync_ads.py`](before/sync_ads.py): the code under review. **It has mistakes on purpose; don't reuse it.**
- [`after/sync_ads.py`](after/sync_ads.py): the fixed version
- [`tests/test_findings.py`](tests/test_findings.py): one test per finding, run against both versions

The script was written for this sample. It is not client code, and the API key in it is not real.

## Run the tests

```bash
pip install pytest requests
pytest
```
