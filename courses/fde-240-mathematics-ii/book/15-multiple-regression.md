# Regression with more than one cause

> A single-variable fit answers "how does y change with x?". Real questions have many x's that move together, and that is where regression becomes interesting — and where it becomes easy to fool yourself.

## The model

Multiple linear regression fits

```
y = β₀ + β₁x₁ + β₂x₂ + ... + βₚxₚ + ε
```

by choosing coefficients that minimise the sum of squared errors. In matrix form, `β = (XᵀX)⁻¹Xᵀy`, which you should never implement that way; use a solver (`numpy.linalg.lstsq`, or a stats package) for numerical stability.

```python
import numpy as np

def fit(X, y):
    X1 = np.column_stack([np.ones(len(X)), X])   # intercept
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    return beta
```

Each coefficient is the expected change in y for a one-unit change in that x, **holding the others fixed**. That phrase is the whole point and the whole difficulty: in observational data, "holding the others fixed" may describe a situation that never occurs.

## Reading the output

A regression table has four columns worth understanding: estimate, standard error, t-value, p-value. Plus R² and the residual standard error.

**The estimate** is the effect size, in the units of the problem. "Each additional support ticket per 1,000 users is associated with 0.8 points lower satisfaction" is a sentence someone can act on.

**The standard error** says how precisely the data pins the estimate. A coefficient of 0.8 with SE 0.1 is solid; with SE 0.9 it is indistinguishable from zero.

**The t-value** is estimate / SE. **The p-value** is the probability of a t at least that large under the null of no effect. Both are summaries of the same thing; the confidence interval is more useful because it shows the plausible range.

**R²** is the fraction of variance explained. It always rises when you add variables, which is why adjusted R² exists and why R² is not a measure of whether the model is right.

**Residual standard error** is the typical size of the miss, in the units of y. That is often the most decision-relevant number: a model with R² = 0.9 and residual error of 40 ms may be useless for a 20 ms budget.

## The assumptions, and what violating them looks like

Five assumptions underpin the standard errors and p-values.

**Linearity.** The relationship is additive and linear in the coefficients. Violation: residuals show a curve. Fix: transform a variable, add a polynomial or spline, or model the non-linearity explicitly.

**Independence of errors.** Violation: time series (adjacent days correlate), clustered data (users within an organisation), repeated measures. Fix: clustered or mixed-effects models, or aggregate first. Ignoring this makes standard errors too small and p-values too optimistic — the most common serious error in applied regression.

**Homoscedasticity.** Constant error variance. Violation: residuals fan out as fitted values grow, common with money and latency. Fix: log-transform y, or use robust standard errors.

**Normality of errors.** Matters for small samples and for intervals; less for large n by the central limit theorem.

**No perfect collinearity.** If one predictor is a linear combination of others, the coefficients are not identifiable. Near-collinearity inflates standard errors dramatically.

A residual plot — residuals against fitted values — diagnoses the first and third in one glance. Plot it every time; it is the single most informative diagnostic.

## Confounding, the thing regression cannot fix

A coefficient is an association, not a cause, unless the predictors are exogenous. Three failure modes.

**Omitted variable.** Ice cream sales and drowning both rise in summer. A regression of drowning on ice cream finds a strong coefficient and explains nothing. If a confounder is unmeasured, no amount of data fixes it; you need a design (randomisation) or an instrument.

**Collider.** Conditioning on a common effect creates a spurious association between its causes. Restricting to "users who completed onboarding" can make two unrelated traits look related.

**Reverse causation.** Does support response time affect satisfaction, or does an unhappy customer generate more tickets? Both directions produce correlation.

The practical response: draw the causal graph before fitting, name what you cannot measure, and describe the result as an association. "Users with more tickets report lower satisfaction, controlling for tenure" is honest. "Tickets cause dissatisfaction" is not.

## Feature scaling and interpretation

Scaling changes the coefficients but not the predictions. Standardise when comparing coefficients' relative importance, or when a solver is sensitive to scale:

```python
def standardise(xs):
    m = sum(xs) / len(xs)
    s = (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5
    return [(x - m) / s for x in xs], m, s
```

With standardised predictors, a coefficient is "the change in y for a one-standard-deviation change in x", which is comparable across variables. With raw predictors it is "per unit", which is more interpretable for a decision but not comparable across differently-scaled variables.

Do not standardise the outcome unless you are prepared to translate back. A coefficient of 0.3 on a standardised outcome is meaningless to the person asking whether revenue will rise.

## Regularisation, when p is large

With many predictors and modest data, ordinary least squares overfits: coefficients are large and unstable. Two penalties fix it.

**Ridge (L2)** shrinks coefficients toward zero, handling collinearity gracefully. It keeps all variables.

**Lasso (L1)** can set coefficients exactly to zero, performing selection. Useful when you suspect most features are irrelevant, and unstable when predictors are correlated (it picks one arbitrarily).

**Elastic net** blends the two, which is usually the sane default.

The regularisation strength is chosen by cross-validation, not by the training fit. A model tuned on the data it is evaluated on is a model that has memorised the answers.

## What regression is for in engineering

Three legitimate uses, and one illegitimate one.

**Adjusting for known differences.** Comparing team velocity across teams with different ticket sizes: include size as a covariate.

**Quantifying an association for a decision.** "Each extra second of latency is associated with a 7% drop in conversion, controlling for device and traffic source." That is decision-useful even if causal claims are unsafe.

**Residual analysis for anomaly detection.** A model of expected behaviour; large residuals are the anomalies worth investigating.

The illegitimate use: fitting a model to a dataset, finding a high R², and declaring the mechanism understood. Prediction and explanation are different goals, and a model that predicts well can be structurally wrong.

:::practice "Fit something and interrogate it"
1. Generate data with two predictors, one true and one correlated with the first. Fit and observe the coefficients and their standard errors.
2. Add a third, irrelevant predictor. Watch R² rise and adjusted R² not.
3. Multiply one predictor by 1,000 and refit. Explain what happens to its coefficient.
4. Plot residuals against fitted values for a model with a curved relationship. Identify the curve.
5. Simulate a confounder and show that the coefficient on x is biased. Then adjust for the confounder and show the bias shrink.
6. Fit with ridge at three strengths and compare the coefficients. Explain what shrinkage does.
:::

:::resources
WATCH | Regression with more than one cause — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+regression+cause | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I read a coefficient as "holding the others fixed", and I ask whether that situation exists.
- I plot residuals and check for non-linearity and fanning before trusting standard errors.
- I describe observational results as associations, never as causes.
:::
