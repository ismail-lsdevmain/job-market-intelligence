# Job Market Intelligence

Which skills show up together in remote job listings? The first step is getting
the job count right. A company can send applicants for several roles to the
same careers page, and one listing can appear in several searches.

The command checks a local JSON array or searches Himalayas and counts distinct listing
IDs (`guid`). It leaves the input unchanged. The sample contains two jobs
with the same application link and one repeated listing.

## Try it

From the repository root with Python 3.11 or newer on macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m job_market examples/listings.json
python -m unittest discover -s tests
```

The sample prints `3 rows, 2 distinct listing IDs`. Empty arrays are accepted only in summary mode. Missing
or blank IDs produce an error. After editing the source, reinstall the package
before rerunning the tests.

The package uses the Python standard library at runtime. Installation needs
Hatchling to build the wheel. Keep downloaded listings under the ignored
`data/` directory. The sample is synthetic.

## Search remote jobs

```sh
python -m job_market --search "data analyst" --pages 2
```

The [Himalayas API](https://himalayas.app/api) returns numbered search pages.
Each search defaults to one page. The command accepts up to ten per term, waits 1.5 seconds
between requests and stops at an empty page or the reported total.
An empty search prints a message and exits successfully.

Counts cover only the pages fetched. Repeated IDs count once in the distinct
total. Live results can change between requests. The query goes to Himalayas
and the returned listings stay in memory. Network errors and unexpected page
offsets stop the command without reporting a partial count.

### Combine searches

```sh
python -m job_market --search "data analyst" --search "data scientist" --pages 2
```

This requests up to four pages. Each term starts at page one. Repeating the
same term after trimming whitespace makes no extra requests. An empty result
for one term does not stop the others.

The row count includes repeated listings. For the distinct count,
`unique_listings` keeps the first record for each whitespace-trimmed GUID.
Two jobs pointing to the same careers page still count separately if their
GUIDs differ. Reposts with new IDs can therefore count more than once.

## Prepare listings for analysis

Add `--clean-json` to either input mode to print a JSON array instead of counts.

```sh
python -m job_market examples/listings.json --clean-json
mkdir -p data
python -m job_market --search "data analyst" --clean-json > data/analysts.json
```

The export keeps the first row per GUID, including its own description. It
retains the title, company name and slug, extracts text from HTML descriptions
and converts publication timestamps to UTC dates. Missing employer fields
and dates become `null`. Missing descriptions become empty strings. No role
or skill labels are inferred at this stage.

An empty search prints `[]`. Invalid IDs, blank titles and malformed dates
stop the export before it prints any rows. Use a fresh output filename because
shell redirection truncates existing files even if the command fails.
Keep the resulting files local under the ignored `data/` directory.

## Check coverage before comparing skills

Run these commands on the original input. The cleaned export uses different field names.

```sh
python -m job_market examples/listings.json --summary
python -m job_market --search "data analyst" --summary
```

The JSON report counts each GUID once. Check how many descriptions are missing
before interpreting a low skill count. A blank description tells us nothing
about the requirements. Compare `largest_company_count` with `listings` to see
how much one employer contributes. Different slugs can represent the same
employer. Jobs without a slug stay in the total but are excluded from employer
counts. Likewise, `by_month` uses known UTC publication dates only.

An empty array or search returns zero counts and an empty month map in summary
mode. The months describe the fetched sample and cannot establish hiring trends.

### Which skills appear together?

The same `--summary` command reports how many distinct listings mention each
skill and each pair of skills. A description mentioning Python twice and SQL
once contributes one Python listing, one SQL listing and one Python–SQL pair.
Pairs are ordered by count, then alphabetically. Empty results have zero
matched listings, an empty counts object and an empty pair list.

Only cleaned descriptions are scanned. The [dictionary](src/job_market/skills.py)
combines aliases such as PowerBI and Power BI. It skips unknown terms and can
misread ordinary words such as “react”. Mentions include optional and negated
skills. Use these counts to explore the sample, not to infer requirements.

## Compare role predictions

Use Python 3.12 for the tested ML setup. The standard CLI still works without
scikit-learn. In the activated environment, run

```sh
python -m pip install '.[ml]'
python -m unittest discover -s tests
python -m job_market --search "data analyst" --search "data scientist" --predict "Build SQL dashboards for sales teams"
```

You can replace both searches with a path to a raw JSON array. The command
fits three models in memory and prints training counts and one prediction
per model. Only the search terms go to Himalayas. An empty search returns
the usual message. Training needs at least two represented roles.

Title rules label data analysts, data scientists, ML engineers, frontend
developers and full-stack developers. Ambiguous and unmatched titles are
skipped. Recognized role phrases are stripped from descriptions and the
query. Text needs at least one two-character word. Other title clues and
employer boilerplate can remain. Labels are inferred and may be wrong.

The majority baseline always predicts the most common training role.
Multinomial Naive Bayes and class-balanced logistic regression each learn
a TF-IDF vocabulary from descriptions. Unseen words are ignored, so even
an entirely unfamiliar query can receive a prediction. No winner is
selected. These are fit and prediction checks on a changing sample.
Accuracy requires evaluation on held-out employers.

## Evaluate on unseen employers

With the ML extra installed, run

```sh
python -m job_market --search "data analyst" --search "data scientist" --pages 2 --evaluate
```

Evaluation starts with the same title rules as prediction. It drops rows
without a company slug and keeps the lowest GUID for each identical
lowercased feature text. The excluded count covers all these filters after
GUID deduplication. Company slugs are grouped without regard to case.
Three GroupKFold splits hold each employer out once. Each training split
must contain every role. TF-IDF is fit separately inside each split.

Accuracy and macro F1 use pooled out-of-fold predictions. The leader has the
highest unrounded macro F1, weighting each role equally. Exact ties favor
the majority baseline, then Naive Bayes, then logistic regression. This
comparison leaves the three-model prediction command unchanged.

The same folds determine the ranking and the reported scores. An independent
test set is still needed to estimate the selected model's performance.
Different slugs for one employer, near-duplicate templates and title-derived
labels can distort results. Search results change over time.

## Dashboard

From the repository root run `cd web && npm ci && npm run dev` with Node 24.
Use `npm run build` inside web for a static build with relative asset URLs.
The bundled snapshot contains aggregates only. To refresh it from the root
with the ML extra installed, run `python -m job_market.snapshot`. This fetches
two pages per query and replaces web/report.json. Review terms before sharing.

Skill counts include every distinct listing. The classifier selector shows
held-out counts for eligible listings only. Both axes follow `matrix_order`.
Rows are title-derived labels and columns are predictions. The explanatory
terms always describe logistic regression refit on all eligible examples.
For binary models the first class uses the negated coefficients. These words
describe associations with a class and cannot explain an individual error.

Under **Skill mentions**, choose a skill to see what else appears alongside
it. Each percentage uses the number of distinct listings mentioning the
selected skill. With **All listings**, the denominator includes descriptions
with no tracked skills. Searching narrows the displayed rows only. Shares
can add up to more than 100% because one job can mention several skills.
The model comparison stays on the full eligible sample.

Run `node --test overlap.test.mjs` from web to check the chart calculations.

### Try a role prediction

Enter responsibilities in the dashboard to compare Data Analyst and Data
Scientist locally. Refreshing the snapshot also fits a separate class-balanced
logistic regression on title-labeled descriptions containing at least one
word from a fixed vocabulary. The browser uses raw term counts, stored IDF
weights and L2 normalization. It returns the second class for a positive
decision score and the first otherwise. Without any weighted matches it
abstains. If either class is missing, the preview is disabled.

This compact model is independent of the leaderboard. Its accuracy has not
been measured on held-out employers. A single word can determine the result
and unrelated jobs can still receive a label. Matched terms may support
either class. The browser sends no description to a prediction service.

With Node 24 and the ML extra installed, the Python test suite checks
JavaScript predictions and decision scores against scikit-learn.

### Compare your skills

Select skills to see the share of tracked mentions they cover for each
role. A listing mentioning SQL twice and Python once contributes two mentions.
Selecting SQL covers one of those two. The three most frequent unselected
skills appear first, with alphabetical ties. Selections reset on reload.

This uses the baseline title and usable text rules after GUID deduplication.
Unlike employer validation, it includes listings without employer IDs and
separate listings with identical text. Roles with zero tracked mentions
show no score. Frequency alone cannot establish a hiring requirement.

Run `node --test *.test.mjs` inside web to check coverage and overlap.

## Run the project checks

GitHub Actions checks pull requests and pushes to main with Python 3.12 and
Node 24. To repeat the checks from the repository root in a fresh virtual
environment on Ubuntu, run

```sh
python -m pip install '.[ml]' playwright==1.62.0
python -m pip check
python -m unittest discover -s tests -v
(cd web && npm ci && node --test *.test.mjs && npm run build)
python -m playwright install --with-deps chromium
python tests/dashboard.py
```

The browser test serves web/dist on a temporary loopback port. It checks
the bundled sample, keyboard selection, mobile layout and local predictions.
It fails on page errors or network requests during interaction. Set
`CHROMIUM_PATH` to use an existing Chromium executable instead of downloading
Playwright's browser.
