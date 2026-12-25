# Applied decision science

Two reproducible studies in operational planning and document review. Built with AI assistance. Both use public records and can run without an API key.

## How much electricity will be needed tomorrow?

On 201 daily forecasts, gradient boosting reduced mean absolute error by **17.8%** relative to reusing last week's demand. The largest shortfall fell from 34.82 to 26.85 in the original demand units.

| Forecast | MAE | Actual coverage of 90% band | Mean band width |
|---|---:|---:|---:|
| Same weekday last week | 9.96 | 87.1% | 38.66 |
| Gradient boosting | 8.19 | 89.1% | 32.51 |

**Planning implication.** Trial the boosted forecast alongside the weekly rule. Track underforecasts separately before using a planning margin. Both bands missed their nominal target. A daily total cannot determine hourly peaks or reserve requirements.

[Source and definitions](https://vincentarelbundock.github.io/Rdatasets/doc/fpp2/elecdaily.html) · [CSV](https://vincentarelbundock.github.io/Rdatasets/csv/fpp2/elecdaily.csv) · [Code](demand.py)

The fpp2 elecdaily series covers Victoria, Australia in 2014. Each forecast uses a known workday flag, weekly position, demand lags of 1, 7 and 14 days and the previous week's mean. Observed same-day temperatures are excluded. The first 14 days supply lags, 90 rows train the initial model and 60 forecasts initialise the rolling error window. The model refits daily on earlier rows only. Each symmetric band uses the upper empirical 90th percentile of the previous 60 absolute errors for that model. A single historical year offers limited evidence about seasonal stability or transfer to another grid.

## Which deadline belongs in the bid calendar?

[Irish marine consultancy tender 740713-2026](https://ted.europa.eu/en/notice/740713-2026/pdf), lot 0001, section 5.1.12, lists two deadlines. Clarification requests closed on 6 November. Bids closed on **20 November 2026 at 12:00 UTC+01:00**.

[The verifier](tender.py) reads a selected English-language lot excerpt and reports the matching line, quotation and timestamp. Missing, invalid or duplicated fields require review. An optional local language model can propose a date. The verifier rejects mismatches. Tests use selected fields transcribed from six Irish notices published by TED. The fixtures for [224080-2025](https://ted.europa.eu/en/notice/224080-2025/pdfs#page=2) and [397569-2025](https://ted.europa.eu/en/notice/397569-2025/pdfs#page=2) cover the shorter `UTC+1` spelling. The verifier cannot verify later amendments, authenticate a source or resolve multiple lots. Always consult the current official notice.

## Reproduce

Use Python 3.12 in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -m unittest test_projects
python demand.py
python tender.py
```

For offline replay use `python demand.py elecdaily.csv` with the linked CSV. For a selected lot, retain the TED publication number on its own line and run `python tender.py lot.txt --expected-notice 740713-2026` with the publication number from your source. Pass an installed Ollama model name after the excerpt filename to try local extraction. The deterministic checks and historical replay were run offline with the source CSV. The model integration has not been benchmarked or run here.
