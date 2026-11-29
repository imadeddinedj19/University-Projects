<!-- Reference copy of communication-channel-purchase-analysis/README.md. Image paths are relative to that project folder. -->

# Does the communication channel change the chance of a purchase?

*Advanced Business Analytics – Data Imputation Techniques · SGH Warsaw School of Economics*

## In one sentence

A company contacted its customers through two different marketing channels. We wanted to know which channel actually gets more people to buy. The catch was that we didn't know the outcome for about 1 in 8 customers, so we had to answer the question without pretending that missing data wasn't there.

<p align="center">
  <img src="images/1-missing-data.png" alt="1 in 3 Channel B results was missing, compared with 10% for Channel A" width="32%">
  <img src="images/2-why-not-drop.png" alt="Without assumptions, the possible purchase rates of Channel A (5.2–14.9%) and Channel B (9.1–41.1%) overlap; missing Channel A customers bought at an estimated 11.9% vs 5.7% observed" width="32%">
  <img src="images/3-result.png" alt="Out of 100 customers, 5 buy through Channel A and 11 through Channel B" width="32%">
</p>

---

## The business question

11,304 customers took part in a marketing study. Each one was put into one of three groups:

| Group | Customers | What happened |
|---|---|---|
| No contact | 3,227 | Not contacted at all |
| Channel A | 7,315 | Contacted through channel A |
| Channel B | 762 | Contacted through channel B |

Then we recorded whether each customer **bought the product (a new deposit)**. The main question: **is Channel B better than Channel A, or does it only look that way?**

## Why this wasn't a simple "compare the percentages" job

**1. Part of the answer was missing.**
For 1,407 customers (12.4%) we don't know whether they bought. The gaps weren't spread evenly either:

- In **Channel B, 32% of outcomes were missing**, compared with under 10% in Channel A.
- The missing values were concentrated among the customers most likely to buy: those whose previous campaign was a success, and those over 60.

If you just delete the incomplete rows (the shortcut most people take), you throw away a third of Channel B and only a tenth of Channel A. That puts a bias right into the comparison you care about.

**2. The groups weren't comparable.**
Customers were assigned at random, but Channel B still ended up with older customers (48 vs 40 on average) and fewer people with a housing loan. Both of those traits go with buying more. So part of Channel B's raw advantage might come from *who* was in the group, not from the channel itself.

**3. The raw data alone couldn't settle the question.**
Suppose you make no assumptions about the unknown customers: every one of them could be a buyer or a non-buyer. Then the true purchase rate could be anywhere from **5.2% to 14.9% for Channel A** and from **9.1% to 41.1% for Channel B**. These are called worst-case bounds. The ranges overlap, so the observed data by itself can't even promise that B beats A. To say anything, you need an explicit, defensible model of the missing outcomes.

## What we did

1. **Explored the data and the gaps.** We looked at distributions and group balance, and mapped exactly where the data was missing.
2. **Tested *why* data was missing.** We built a model to predict whether an outcome would be missing. It showed that missingness depends on customer characteristics, so the data is **not "missing completely at random"** and dropping rows is risky.
3. **Built a fair comparison.** We used a logistic regression model that compares Channel A and B *while holding age, housing loan and previous-campaign result constant*. In plain terms, it compares like with like.
4. **Filled the gaps in a principled way (multiple imputation).** We didn't guess each missing outcome once. We created **20 plausible versions of the full dataset**, each with the missing outcomes filled in from what similar customers did. We then ran the analysis on all 20 and combined the results (Rubin's rules). This keeps every customer in the analysis and carries the uncertainty about the gaps through to the final answer.
5. **Stress-tested the conclusion.** We checked whether the result still holds if the missing customers behave *differently* from what the model assumes (a sensitivity analysis under "missing not at random").

## What we found

- **Channel B works better than Channel A.** Holding the customer profile constant, Channel B gives about **2.3 times the odds of a purchase** compared with Channel A. If everyone were contacted through Channel A, we'd expect about **5% to buy**. Through Channel B it would be roughly **11%**.
- **Channel A was no better than not contacting people at all**, once customer differences were taken into account.
- **The strongest predictor of buying was past behaviour.** Customers whose previous campaign was a success were about 12 times more likely (in odds) to buy again.
- **The winner is robust.** The simple approach (dropping incomplete rows) and the more rigorous approach (multiple imputation) agree on the comparison: the odds ratio is 0.44 in both. Multiple imputation is slightly more precise because it uses all 11,304 customers.
- **But dropping rows got the numbers wrong.** The missing customers weren't like the ones we could see. In Channel A, they would have bought at an estimated **11.9%, about double the 5.7% we observed**, largely because many of them had said yes to a previous campaign (18% vs 3%). Across all groups, imputed customers bought at 9.8% vs 5.7% observed. This is the difference between a **contrast** (A vs B, which held steady) and a **level** (how many people each channel actually converts, which deleting rows understated).
- **The honest caveat:** the conclusion survives moderate assumptions about the missing customers. If those customers behaved very differently by channel (in a direction that favours A), the advantage of B could stop being statistically significant. No method can fully rule that out using the observed data alone, so we tested it and reported it openly.

## What this means in practice

If the business has to choose where to spend its marketing budget, the evidence points to **Channel B**. The data also suggests **Channel A may not be worth its cost** in its current form. More broadly, the project shows why "just drop the missing rows" is a risky default. Here, the missing data hit the very group we were trying to evaluate. The shortcut happened to pick the right winner, but it undercounted buyers, and you only know it was "lucky" because you did the proper analysis.

---

## Methods and tools (for the technical reader)

- **Missing-data mechanisms:** MCAR / MAR / MNAR assessment with a logistic model for the missingness indicator, chi-square tests and Welch's t-test, plus worst-case bounds on purchase rates
- **Complete-case analysis** with logistic regression, Wald and likelihood-ratio tests of the β₁ − β₂ contrast, Hosmer–Lemeshow, AUC, and inverse probability weighting (IPW) as a check
- **Multiple imputation (MICE / FCS logistic, m = 20, proper imputation)** with an auxiliary variable (education) and a quadratic age term, pooled with **Rubin's rules**
- **Imputation diagnostics:** fraction of missing information (FMI = 0.24), relative increase in variance (RIV = 0.31), relative efficiency (98.8%), stability across imputations
- **MNAR sensitivity analysis:** delta-adjustment (pattern-mixture) with common and channel-specific shifts
- **Stack:** Python with pandas, NumPy, SciPy, statsmodels and Matplotlib

## Files

| File | What it is |
|---|---|
| [`Project_Report.pdf`](Project_Report.pdf) | The full written report (12 pages) with tables and figures |
| [`ABA_kb24.ipynb`](ABA_kb24.ipynb) | Jupyter notebook with all the code and outputs |
| [`kb24.csv`](kb24.csv) | The dataset (11,304 customers; `.` = unknown outcome) |
| [`requirements.txt`](requirements.txt) | Python packages needed to run the notebook |

### Running it

```bash
pip install -r requirements.txt
jupyter notebook ABA_kb24.ipynb
```

The notebook reads `kb24.csv` from the same folder and writes tables and figures to a local `results/` folder.

## Team

Group project by Conrad Nowowiejski, Ilias Bouchihab, Illia Kukharuk, **Imad Eddine Djehlane** and Maciej Pawlak.

My part was **the multiple imputation under MAR (Part 3b)**: choosing the imputation model, generating the 20 imputed datasets, pooling the results with Rubin's rules, and testing how sensitive the result is to the imputation model.
