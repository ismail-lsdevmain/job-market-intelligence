# Job Market Intelligence

Which skills show up together in remote job listings? The first step is getting
the job count right. A company can send applicants for several roles to the
same careers page, and one listing can appear in several searches.

The current command checks a local JSON array and counts distinct listing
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

The sample prints `3 rows, 2 distinct listing IDs`. Empty arrays and missing
or blank IDs produce an error. After editing the source, reinstall the package
before rerunning the tests.

The package uses the Python standard library at runtime. Installation needs
Hatchling to build the wheel. Keep downloaded listings under the ignored
`data/` directory. The sample is synthetic. Live collection and analysis
are planned.
