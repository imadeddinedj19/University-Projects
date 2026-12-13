# Who will finish in the top 10 at the Engelberg ski jumping World Cup?

*Machine Learning in Python · SGH Warsaw School of Economics*

## In one sentence
Using ten seasons of official World Cup results, we forecast the top 10 and the winner's score for the men's competition in Engelberg on 20 December 2026. The hard part is that ski jumping is noisy enough that even the best form guide gets only about 6 of the 10 names right.

---

## The question
Forecast, before the competition:

| What | Details |
|---|---|
| Event | FIS Ski Jumping World Cup, men's individual, Engelberg (SUI), large hill HS140 |
| Date | 20 December 2026 |
| Forecast 1 | the jumpers finishing 1st–10th |
| Forecast 2 | the winner's total score |

**The main question: how many of the real top 10 can a well-validated model catch, and is it better than just following current form?**

## Why this wasn't a simple "rank by World Cup standings" job

**There was no dataset.** Everything had to be collected from the FIS results database: 282 individual World Cup competitions from 2016/17 to December 2026, 13,517 results and 267 jumpers. Along the way the data had to be cleaned: one competition used a different page layout, and five jumpers appear under two spellings of their name.

**The sport is noisy.** Wind and one bad jump can send a favourite to 20th place. Across 58 validation competitions, every method tested (from "rank by the last 5 results" to gradient boosting) caught about 6 of the real top 10. The question becomes whether a model adds anything on top of plain form.

**Timing matters.** The forecast is due before the competition, while results keep arriving. In back-testing, forecasting three competitions early cost about half a correct name. On past Engelberg Sundays, knowing Saturday's result on the same hill was worth more than one name.

## What we did
1. **Collected the data** with a scraper of the official FIS results pages, saved as CSV so the notebook runs offline.
2. **Built features without looking into the future.** Every feature for a competition uses only earlier competitions: recent form (last 1, 5 and 10 competitions), season points, last season's points, regular participation, and past results on the same hill. Using information that wouldn't be available at forecast time is called **data leakage**, and it is the most common way forecasting projects fool themselves.
3. **Trained three regression models** (**linear regression**, **random forest**, **gradient boosting**) to predict the World Cup points each jumper would earn, then ranked jumpers by the prediction.
4. **Validated by time, not at random.** Training on 2017/18–2023/24, choosing the model on 2024/25–2025/26, and a final check on the current season. The score is the one the course grades: top-10 names caught per competition.
5. **Picked the simplest model that was as good as the best** (the **one-standard-error rule**). All three tied, so linear regression won.
6. **Predicted the winner's score separately** from past Engelberg winning scores, testing six simple rules on 16 past Engelberg competitions.

## What we found
- **About 6 of 10 is the realistic level.** The chosen model caught 5.93 of the top 10 per competition in validation, against 5.86 for "rank by last 5 results". On the current season the gap was wider: 5.43 vs 4.86.
- **Complex models added nothing here.** Linear regression, random forest and gradient boosting scored exactly the same on unseen seasons. Recent form is most of the signal, and hill history adds a little.
- **Picking the winner is much harder** than picking the top 10: about 30% for any method.
- **Engelberg winners score more than the average large-hill winner.** The best rule for the winner's score, the mean of the last four Engelberg winning scores, was off by about 14 points on average.
- **Forecast (as of 13 December 2026):** Embacher, Lindvik, Kobayashi, Lanišek, Nikaido, Ortner, Zimmermann, Nakamura, Langmo, Tschofenig. Winner's score: **306.4**.

**The honest caveat:** the models only see results, not injuries, team selection or the weather forecast, and places 9–12 are separated by about one predicted point.

## What this means in practice
For noisy outcomes, a careful feature set and an honest time-based validation matter more than the algorithm. The most valuable "feature" here turned out to be freshness: rerunning the forecast after the last available competition beats any model upgrade.

---

## Methods and tools (for the technical reader)
- Data: FIS results database (calendar, event and results pages), scraped with `requests` and `BeautifulSoup`; 282 competitions, 13,517 results.
- Target: World Cup points (100 … 1 for places 1–30, 0 otherwise); candidates = starters in the last 10 competitions, non-starters scored 0.
- Features: `form5`, `form10`, `last_race`, `starts10`, `season_points`, `prev_season_points`, `hill_starts`, `hill_avg`, all strictly from earlier competitions.
- Models: `LinearRegression`, `RandomForestRegressor` (300 trees, min leaf 20), `GradientBoostingRegressor` (200 trees, depth 3, lr 0.05), from scikit-learn.
- Validation: season-based split (191 / 58 / 7 competitions); metrics: top-10 hits, winner hit rate, MAE; selection by the one-standard-error rule.
- Extra checks: forecast horizon (1 vs 3 competitions ahead), walk-forward test of Engelberg Sundays with and without Saturday's result, walk-forward back-test of six winner-score rules.
- Stack: Python, pandas, NumPy, scikit-learn, Jupyter.

## Files
| File | What it is |
|---|---|
| `projects_Djehlane.ipynb` | the full project: data, features, validation, final forecast |
| `report.md` | step-by-step report of every decision and result |
| `download_fis_data.py` | downloads the results from FIS and writes the CSV files |
| `data/races.csv` | one row per competition (282) |
| `data/results.csv` | one row per jumper per competition (13,517) |
| `requirements.txt` | Python packages |

### Running it
```bash
pip install -r requirements.txt
```
```bash
python download_fis_data.py
```
```bash
jupyter nbconvert --to notebook --execute --inplace projects_Djehlane.ipynb
```
Skip the download step to reproduce the forecast exactly from the saved data (13 December 2026).

## Team
Individual project by **Imad Eddine Djehlane**.
