<!-- Reference copy of communication-channel-purchase-analysis/README.md. Image paths are relative to that project folder. -->

# Does the communication channel change the chance of a purchase?

**A case study in why missing data deserves more than a `dropna()`**

*Advanced Business Analytics – Data Imputation Techniques · SGH Warsaw School of Economics*

## In one sentence

We compared two marketing channels to see which one gets more customers to buy. For 1 in 8 customers we didn't know what they did, and those gaps were concentrated in exactly the group and the kind of customers that mattered most. So the real work was handling the missing data honestly before trusting any answer.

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

Then we recorded whether each customer **opened a new deposit**. This is the outcome variable `y_newdeposit`: `1` = yes, `0` = no, `.` = **unknown**. The main question: **is Channel B better than Channel A, or does it only look that way?**

## Why the missing data is the real story

The usual reflex with missing values is to delete those rows and move on. That's called **complete-case analysis**. It's only safe if the missing customers are a random sample of everyone, which is called **missing completely at random (MCAR)**. Here, they clearly weren't.

**1. The gaps were uneven: they hit the group we were trying to judge.**
1,407 outcomes (12.4%) were unknown, but **32% were missing in Channel B** compared with under 10% in Channel A. Deleting rows throws away a third of one channel and a tenth of the other, right in the comparison that matters.

**2. The missing customers weren't ordinary customers.**
They were concentrated among the **likeliest buyers**: people who had said yes to a previous campaign (37% of them had missing outcomes) and customers over 60 (30%). A model that predicts *whether an outcome is missing* confirmed it. Missingness depends on customer characteristics, so the data is not MCAR.

**3. Without a model of the gaps, the raw data couldn't pick a winner.**
If every unknown customer could be a buyer or a non-buyer, the true purchase rate could be anywhere from **5.2% to 14.9% for Channel A** and **9.1% to 41.1% for Channel B**. These are called **worst-case bounds**. The ranges overlap, so the observed data alone can't even promise that B beats A.

**4. A quarter of the information was missing.**
For the A-vs-B comparison, the **fraction of missing information (FMI)** was **24%**. Put simply, about a quarter of what the data could have told us about this question was lost to the gaps. Any answer that ignores that sounds more certain than it really is.

**5. How the missing customers behaved could still change the decision.**
We tested what happens if the missing customers bought differently from similar customers we could see. That kind of missingness is called **missing not at random (MNAR)**. If missing Channel A customers had about 4.5 times the odds of buying of their look-alikes, and missing Channel B customers about 4.5 times lower odds, B's advantage would stop being statistically significant. Smaller departures leave the conclusion intact.

On top of that, **the groups weren't comparable**. Despite random assignment, Channel B had older customers (48 vs 40 on average) and fewer with a housing loan, and both traits go with buying more. So every comparison has to hold customer profile constant.

## What we did

1. **Mapped the missing data.** We looked at how much was missing, in which groups and for which kinds of customers.
2. **Tested *why* it was missing.** We used a logistic regression for the missingness indicator, plus chi-square and t-tests. The result rejected MCAR and supported working under **missing at random (MAR)**: once you know a customer's characteristics, whether their outcome is missing doesn't depend on what they actually did.
3. **Built a fair comparison.** We used a logistic regression that compares Channel A and B *while holding age, housing loan and previous-campaign result constant*. In plain terms, it compares like with like.
4. **Ran the shortcut as a benchmark.** We fitted the model on complete cases only, so we could see what deleting rows would tell you.
5. **Filled the gaps properly with multiple imputation.** We created **20 plausible versions of the full dataset**, analysed each one and combined the results using **Rubin's rules**. This keeps all 11,304 customers and carries the uncertainty about the gaps into the final answer. (See the example below.)
6. **Stress-tested the conclusion.** We checked whether it survives if the missing customers behave differently from what the model assumes (the MNAR sensitivity analysis).

### How a gap gets filled: one real customer

Take a customer from the data whose outcome is `.`: Channel A, 61 years old, no housing loan, **said yes to the previous campaign**.

1. The imputation model, trained on the customers we *can* see, says someone like this buys with about **49% probability**.
2. We don't write down the single most likely answer. That would be "no", since 49% is just under half. Instead we **flip a coin weighted 49/51**, a Bernoulli draw, and record whatever comes up.
3. We do this for all 1,407 unknown customers. That's one completed dataset.
4. We repeat it 20 times. Each version comes out slightly differently because the coins land differently. In a demo run, Channel A's purchase rate ranged from 6.1% to 6.5% across the first five rounds, and Channel B's from 11.5% to 13.9%.

Why the coin flip matters: if you filled every gap with its most likely answer, almost every unknown customer would become a "no", because most individual probabilities are below 50%. You'd systematically undercount buyers. That's the same bias as deleting them, just better hidden.

## What we found

**Dropping rows vs handling the missing data properly:**

| Question | Delete missing rows | Multiple imputation |
|---|---|---|
| Which channel wins? | Channel B (odds ratio A/B 0.44) | **Channel B (0.44): same answer** |
| Customers used | 9,897 | **All 11,304** |
| Channel A purchase rate | 5.7% | **6.3%** |
| Channel B purchase rate | 13.3% | **13.3%** |
| What the missing A customers would have done | Ignored | **≈ 11.9% would have bought, double the observed rate** |
| Uncertainty from the gaps | Assumed away | **Built in (24% of the information was missing)** |

- **Channel B works better than Channel A.** Holding customer profile constant, Channel B gives about **2.3 times the odds of a purchase**. If everyone were contacted through Channel A, about **5 in 100** would buy. Through Channel B it would be about **11 in 100**.
- **Channel A was no better than not contacting people at all**, once customer differences were accounted for.
- **The shortcut got the ranking right but the numbers wrong.** Deleting rows kept the same winner, because the comparison between channels (the **contrast**) held steady. But it understated how many people each channel actually converts (the **level**), most clearly in Channel A. There, the hidden customers were often past-campaign "yes" customers: 18% of them vs 3% of the observed ones.
- **Past behaviour was the strongest predictor.** Customers who had said yes to a previous campaign had about 12 times the odds of buying again.
- **The honest caveat:** the conclusion survives moderate departures from our assumptions about the missing customers, but not extreme ones (point 5 above). No method can rule that out from the observed data alone, so we tested it and reported it openly.

## What this means in practice

For the business, the evidence points to **Channel B**, and **Channel A may not be worth its cost** in its current form.

For anyone working with data, the takeaway is bigger than this project. **Missing data is an analysis decision, not a cleaning step.** Before deleting rows, ask three questions:

1. **Where is it missing?** Is it spread evenly, or concentrated in the groups you're comparing?
2. **Who is missing?** Are the missing cases different from the rest, especially on the outcome?
3. **Would it change the answer?** What do the bounds look like, and how sensitive is the result to the missing cases behaving differently?

Here, deleting rows happened to pick the right winner but undercounted buyers. You only know it was "lucky" because you did the proper analysis.

---

## Methods and tools (for the technical reader)

- **Missing-data mechanisms:** MCAR / MAR / MNAR assessment with a logistic model for the missingness indicator, chi-square tests and Welch's t-test, plus worst-case bounds on purchase rates
- **Complete-case analysis** with logistic regression, Wald and likelihood-ratio tests of the β₁ − β₂ contrast, Hosmer–Lemeshow, AUC, and inverse probability weighting (IPW) as a check
- **Multiple imputation (MICE / FCS logistic, m = 20, proper imputation)** with an auxiliary variable (education) and a quadratic age term, pooled with **Rubin's rules**
- **Imputation diagnostics:** fraction of missing information (FMI = 0.24), relative increase in variance (RIV = 0.31), relative efficiency (98.8%), stability across imputations
- **MNAR sensitivity analysis:** delta-adjustment (pattern-mixture) with common and channel-specific shifts. Significance is lost at δ = 1.5 in the adverse scenario.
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
