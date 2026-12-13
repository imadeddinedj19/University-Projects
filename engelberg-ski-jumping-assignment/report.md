# Forecasting the Engelberg World Cup competition, 20 December 2026: project report

*Machine Learning in Python · Assignment 1 · SGH Warsaw School of Economics · Imad Eddine Djehlane*

This report explains, step by step, what was done in `projects_Djehlane.ipynb` and why. Every number below comes from the executed notebook (data downloaded on 13 December 2026).

---

## 1. The task

Forecast, for the men's individual World Cup competition in Engelberg (Switzerland, large hill HS140) on **20 December 2026**:

1. the ten jumpers who finish 1st–10th, and
2. the total score of the winner.

Grading partly depends on how many of the real top 10 are predicted correctly, so the main evaluation metric of the project is exactly that: **top-10 hits per competition**.

## 2. Data

### Sources

No dataset was provided, so all data comes from the official **FIS results database**:

| What | URL pattern |
|---|---|
| Season calendar (men's World Cup) | `https://www.fis-ski.com/DB/general/calendar-results.html?sectorcode=JP&categorycode=WC&gendercode=M&seasoncode=<season>` |
| Competitions within an event | `https://www.fis-ski.com/DB/general/event-details.html?sectorcode=JP&eventid=<id>` |
| Official results of one competition | `https://www.fis-ski.com/DB/general/results.html?sectorcode=JP&raceid=<id>` |

The script `download_fis_data.py` walks through these pages for seasons 2016/17 to 2026/27 and saves:

- `data/races.csv`: **282 competitions** (race id, date, place, season, hill type)
- `data/results.csv`: **13,517 results** of **267 jumpers** (final rank, FIS code, name, nation, total score, number of jumps)

The notebook only reads these two files, so it is fully reproducible offline.

### What is included and what isn't

- **Included:** men's *individual* World Cup competitions (large hill, normal hill, ski flying).
- **Excluded:** team events (they don't measure an individual), qualification rounds (the top jumpers are often pre-qualified, so their results are missing), cancelled competitions, and start lists of competitions not yet held. The parser skips start lists automatically; this mattered because the Titisee-Neustadt competition on 13 December had not been jumped yet at download time.

### Cleaning

- **World Cup points** were added to each result (100, 80, 60, 50, 45, … 1 for places 1–30; 0 below). This is the official standings scale and puts the weight on the top places.
- **Jumpers are identified by FIS code, not name.** Five jumpers appear under two spellings (e.g. "MAEAETTAE Jarkko" and "MAATTA Jarkko"), which would otherwise split their history in two.
- **Layout check.** One competition (Vikersund, 17 March 2024) has a different column layout on the FIS page. The first parser version read it wrongly, which showed up as duplicated jumper-competition rows. The parser now locates columns relative to the 3-letter nation code; after the fix there are 0 duplicates and 0 missing values.
- **Rounds.** For each result the parser counts the jumps, so competitions cut to one round by weather can be recognised (needed for the winner-points rule).

## 3. Features

Each competition is turned into a table with one row per **candidate** jumper. Every feature uses **only competitions before** the one being predicted. This prevents **data leakage** (using information that wouldn't be available at forecast time), which would make validation look better than reality.

**Candidates** are jumpers who started at least one of the last 10 World Cup competitions. A candidate who doesn't start (not selected, didn't qualify, injured) gets 0 points, as in reality.

| Feature | Definition | Reason |
|---|---|---|
| `form5` | mean WC points over the last 5 competitions (0 if absent) | current form |
| `form10` | the same over the last 10 | steadier form |
| `last_race` | WC points in the most recent competition | very short-term form |
| `starts10` | number of starts in the last 10 | regular team member or not |
| `season_points` | WC points so far this season | official standings |
| `prev_season_points` | WC points in the whole previous season | long-term level, useful early in the season |
| `hill_starts` | starts on this hill in its last 8 competitions | experience on the hill |
| `hill_avg` | mean WC points on this hill (last 8 competitions there); `form10` if no history | some jumpers suit some hills |

**Target:** World Cup points earned in the competition. The result is a modelling table of 22,117 jumper × competition rows, starting in 2017/18 (2016/17 only provides the "previous season" for 2017/18).

## 4. Validation design

Because the data is a time series, a random split would let models learn from the future. The split is by season:

| Set | Seasons | Competitions | Purpose |
|---|---|---|---|
| Training | 2017/18 – 2023/24 | 191 | fit models |
| Validation | 2024/25 – 2025/26 | 58 | compare and choose |
| Test | 2026/27 so far | 7 | final check on the current season |

**Metrics**, computed per competition and averaged:

- **Top-10 hits** (main): how many of the 10 jumpers with the highest prediction finished in the real top 10.
- **Winner correct:** whether the jumper predicted 1st actually won.
- **MAE of WC points:** mean absolute error of predicted points.

**Baseline:** no model, just rank by `form5`.

**Selection rule, fixed before seeing results:** choose the model with the most validation top-10 hits. If several are within one standard error of the best, choose the simplest. This is the **one-standard-error rule**: a difference smaller than the noise in the estimate is not evidence that a more complex model is better.

## 5. Models and results

Three standard regression models were compared:

- **Linear regression:** a weighted sum of the features.
- **Random forest:** 300 trees, at least 20 rows per leaf.
- **Gradient boosting:** 200 shallow trees (depth 3), learning rate 0.05.

The tree settings were chosen to limit overfitting, not tuned on the validation set, so the comparison stays fair.

| Method | Validation top-10 hits (± std. error) | Validation winner correct | Test top-10 hits | Test winner correct |
|---|---|---|---|---|
| Baseline (`form5`) | 5.86 ± 0.19 | 34.5% | 4.86 | 42.9% |
| Linear regression | **5.93 ± 0.21** | 29.3% | **5.43** | 28.6% |
| Random forest | 5.93 ± 0.21 | 31.0% | 5.29 | 28.6% |
| Gradient boosting | 5.93 ± 0.20 | 27.6% | 5.14 | 28.6% |

**Interpretation.**

- Every method catches about **6 of the real top 10** per competition. Ski jumping is noisy (wind, gate changes, one bad jump), so a much higher score isn't realistic from results data alone.
- The models beat the baseline slightly in validation and more clearly on the current season (5.1–5.4 vs 4.9).
- The three models tie in validation. The more flexible tree models find nothing that the linear model misses.
- **Chosen model: linear regression**, by the one-standard-error rule. It is as accurate as the others, the simplest, and interpretable. It also did best on the test season, though 7 competitions are too few for that to count as evidence.
- Picking the winner is much harder than picking the top 10: about 30% for any method.

**What drives the predictions.** In the linear model, the effect of a one-standard-deviation increase on predicted points is largest for `last_race` (+4.1), `form5` (+3.4) and `form10` (+3.3). Hill history (`hill_avg`, +1.3) and season points (+1.1) add a little. The three form features have nearly equal coefficients because they're highly correlated (**multicollinearity**). This doesn't hurt prediction, but no single coefficient should be read in isolation.

## 6. Does the timing of the forecast matter?

The forecast is made on 13 December, three competitions before the target (Titisee-Neustadt on 13 December and Engelberg on 19 December are still to come). Two checks:

| Check | Top-10 hits |
|---|---|
| Validation + test seasons, forecast 1 competition ahead | 5.88 |
| Same, forecast 3 competitions ahead | 5.37 |
| Engelberg Sunday competitions 2020–2025, without Saturday's result | 5.33 |
| Same, with Saturday's result (walk-forward model) | 6.67 |

Fresh information is worth roughly half a correct name in general, and Saturday's result on the same hill was worth more than one name on past Engelberg Sundays (6 editions, so a rough estimate). **Recommendation:** after the competition on 19 December, run `python download_fis_data.py` and re-run the notebook, then submit the updated forecast before the form closes at 16:00 on 20 December. The code needs no changes.

## 7. The winner's points

The winning score depends mainly on the hill and conditions, not on *who* wins (two good jumps on a large hill score roughly 270–330). So it's predicted separately, from past winning scores. Competitions cut to one round are excluded, since their scores are roughly half and a cut can't be predicted in advance.

Six simple rules were back-tested walk-forward on every Engelberg competition from 2018/19 onward (16 competitions):

| Rule | MAE | Bias |
|---|---|---|
| **Mean of the last 4 Engelberg winning scores** | **13.9** | −4.2 |
| Mean of all previous Engelberg winning scores | 16.2 | −9.8 |
| Linear trend over previous Engelberg scores | 18.5 | −8.2 |
| Mean of this season's large-hill winning scores | 19.1 | −15.9 |
| Last Engelberg winning score only | 19.9 | −1.5 |
| Mean of last season's large-hill winning scores | 23.0 | −20.3 |

Engelberg winners score more than the average large-hill winner (the "all large hills" rules are biased downwards), and a single previous edition is too noisy. The chosen rule is the **mean of the last 4 two-round Engelberg winning scores**: 330.2, 310.0, 310.5 and 274.8 → **306.4 points**. With a typical error of about ±14 points, a realistic range is roughly 290–320.

## 8. Final forecast

The linear regression was refit on all 2017/18–2026/27 competitions and applied to the candidates for Engelberg on 20 December 2026, using results up to Titisee-Neustadt on 12 December.

| Pos. | Jumper | Nation | Predicted WC points |
|---|---|---|---|
| 1 | Stephan Embacher | AUT | 56.4 |
| 2 | Marius Lindvik | NOR | 55.3 |
| 3 | Ryoyu Kobayashi | JPN | 37.8 |
| 4 | Anže Lanišek | SLO | 35.7 |
| 5 | Ren Nikaido | JPN | 34.7 |
| 6 | Maximilian Ortner | AUT | 33.2 |
| 7 | Raffael Zimmermann | AUT | 28.8 |
| 8 | Naoki Nakamura | JPN | 25.2 |
| 9 | Isak Andreas Langmo | NOR | 24.7 |
| 10 | Daniel Tschofenig | AUT | 23.7 |

Just outside: Jan Hörl (23.5), Clemens Aigner (20.5), Sandro Hauswirth (20.3).

**Winner's points: 306.4**

The predicted points are *expected* World Cup points, so they average over good and bad days. That's why even the favourite is predicted ~56 rather than 100.

## 9. Limitations

- The model only sees results. It doesn't know about injuries, illness, team selection or equipment.
- Wind and weather cause much of the randomness. About 6/10 is a realistic ceiling for results-based forecasts.
- The current season has only 7 competitions, so the test estimate is uncertain.
- A jumper returning after a long break (not among the last 10 competitions) would not be a candidate.
- Places 9–12 are separated by about one predicted point, so they are close to a coin flip.

## 10. Questions a lecturer might ask

**Why not a random train/test split?** Rows from the same competition, and from neighbouring weeks, would land on both sides, and the model would be validated on the past using the future. A split by season mimics the real forecast.

**Why predict World Cup points instead of rank?** Points are on the scale that matters: the gap between 1st and 5th is large, while the gap between 35th and 45th is zero. Regression on points puts the model's effort where the top 10 is decided.

**Why are the models so close to the simple baseline?** Recent form explains most of what can be explained. The models add a modest, consistent gain by combining several kinds of form with hill history and participation. Being honest about a small gain is better than claiming a large one.

**Why linear regression if gradient boosting is "more powerful"?** It scored the same on unseen seasons. With equal accuracy, the simpler, more interpretable model is preferred (one-standard-error rule).

**How do you know there is no leakage?** Every feature is computed from competitions with a smaller race number than the target, and the target competition's own results are only used as the label.
