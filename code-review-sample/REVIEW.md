# Code review: `sync_ads.py`

**Scope:** one Python file (36 lines) that loads daily ad statistics into SQLite and reports return on ad spend (ROAS).
**Not covered:** the ads API itself, the server it runs on, and who has access to either.

## Summary

Don't use the ROAS figure for budget decisions yet. It can show a losing campaign as profitable (finding 5), and some campaigns may be missing from the data without any error (finding 3). The API key also needs to be replaced (finding 1).

All seven findings are fixed in [`after/sync_ads.py`](after/sync_ads.py). Each has a test that shows the problem in the old code and the result in the new code.

| # | Finding | Priority | Type |
|---|---|---|---|
| 1 | API key is in the code and in the request URL | Fix now | Security |
| 2 | SQL is built from text, so input can change the query | Fix now | Security |
| 3 | Failed rows are dropped without an error | Fix now | Wrong data |
| 4 | Running the job twice counts everything twice | Fix now | Wrong data |
| 5 | ROAS is an average of daily ratios | Fix now | Wrong result |
| 6 | A day with no spend crashes the report | Fix soon | Reliability |
| 7 | No timeout, and API errors are not noticed | Fix soon | Reliability |

## Findings

### 1. API key is in the code and in the request URL

Anyone who can read the repository has the key, and it stays in Git history after it is deleted. URLs are also often written to server and proxy logs.

**Fix:** read the key from an environment variable and send it in a header.
**You also need to:** create a new key and switch the old one off. Changing the code alone does not protect a key that has already been shared.

### 2. SQL is built from text, so input can change the query

Asking for the campaign `nothing' OR '1'='1` returns figures from every campaign.

**Fix:** pass values as parameters (`?`), never as part of the SQL text.

### 3. Failed rows are dropped without an error

`except: pass` hides every failure. A campaign called `Women's shoes` is never saved, because the apostrophe breaks the SQL, and nobody is told.

**Fix:** let errors stop the job, and save all rows or none.

### 4. Running the job twice counts everything twice

The table has no unique key, so a retry adds the same day again.

**Fix:** make date + campaign the primary key and update the row if it already exists. This also picks up figures the ad platform corrects later.

### 5. ROAS is an average of daily ratios

A day with 10 of spend counts as much as a day with 1,000.

| Day | Spend | Revenue | ROAS |
|---|---|---|---|
| 1 | 10 | 100 | 10.0 |
| 2 | 1,000 | 500 | 0.5 |
| **Old report** | | | **5.25** |
| **Correct: total revenue / total spend** | 1,010 | 600 | **0.59** |

**Fix:** divide total revenue by total spend.

### 6. A day with no spend crashes the report

Dividing by zero stops the report for the whole campaign.

**Fix:** return "no value" when there was no spend.

### 7. No timeout, and API errors are not noticed

Without a timeout the job can hang forever. An error response that contains an empty `data` list looks the same as a day with no ads.

**Fix:** set a 30-second timeout and stop on error responses.

## After the fix

1. Replace the API key.
2. Reload past data: the old table may have both missing and duplicated rows, and the new code can't repair it.
3. Compare one month of totals with the ad platform before using the report again.
