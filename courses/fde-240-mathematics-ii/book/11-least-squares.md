# Least squares and regression

> A line of best fit is a projection. Once you see that, regression stops being a black box.

## The problem

Given points (xᵢ, yᵢ), find the line ŷ = a + bx minimising the sum of squared residuals:

S(a, b) = Σ (yᵢ − a − b xᵢ)².

Squaring is a choice: it penalises large errors heavily and makes the derivative linear, which gives a closed-form solution. It is not the only choice — absolute error gives the median line — but it is the one with the cleanest algebra.

## The formulas

With x̄ and ȳ the means:

b = Σ (xᵢ − x̄)(yᵢ − ȳ) / Σ (xᵢ − x̄)² = Cov(x, y) / Var(x)
a = ȳ − b x̄

The line passes through (x̄, ȳ), always. The slope is the covariance divided by the variance of x: how much y moves per unit of x, in the units of the data.

This is the same as the projection formula from Chapter 8, with the vector of ones and the vector x as the two directions you project onto.

## The matrix form

Write the model as y ≈ Xβ, where X is n × (p + 1) with a column of ones and p feature columns, and β is the coefficient vector. Minimise ‖Xβ − y‖².

The normal equations:

XᵀX β = Xᵀ y, so β̂ = (XᵀX)⁻¹ Xᵀ y (in exact arithmetic).

The residual y − Xβ̂ is orthogonal to every column of X — the defining property of a projection. That orthogonality is why the normal equations have that form: Xᵀ(y − Xβ̂) = 0.

In code, never form the inverse. Use `numpy.linalg.lstsq` (or a QR/SVD-based solver), which handles rank deficiency and conditioning far better.

## Goodness of fit

Total sum of squares: SST = Σ (yᵢ − ȳ)².
Residual sum of squares: SSE = Σ (yᵢ − ŷᵢ)².
R² = 1 − SSE/SST.

R² is the fraction of variance explained by the model. It is in [0, 1] for a model with an intercept, and it never decreases when you add a feature — which is why adjusted R² exists and why R² alone is a bad model-selection criterion.

A high R² does not mean the model is right: a flexible model can fit noise. A low R² does not mean the features are useless: the relationship may be non-linear, or the noise may dominate.

## Gradient descent

When p is large or the model is not linear in its parameters, solve numerically. For least squares, the loss is convex, and gradient descent is:

β ← β − η · (2/n) Xᵀ(Xβ − y).

The learning rate η must be small enough for stability; too large diverges, too small takes forever. Feature scaling matters: unscaled features make the loss surface a narrow valley, and gradient descent zigzags.

The closed form is exact and fast for small p; gradient descent scales to large data and generalises to models with no closed form. Both are worth being able to write from memory.

## Regularisation

When features are correlated or numerous, XᵀX is nearly singular and coefficients become huge and unstable. Add a penalty:

- **Ridge (L2)**: minimise ‖Xβ − y‖² + λ‖β‖². Solution (XᵀX + λI)⁻¹Xᵀy. Shrinks coefficients smoothly; keeps all features.
- **Lasso (L1)**: adds λ‖β‖₁. Produces sparse coefficients; selects features.

λ is chosen by cross-validation, not by intuition. The intercept is normally not penalised.

:::box warn "Regression assumptions, stated plainly"

Linear in parameters; errors independent; errors with constant variance (homoscedasticity); no perfect collinearity. Violations do not make the fit impossible — they make the standard errors, and therefore the confidence intervals, wrong. A coefficient with a confident-looking interval from a misspecified model is the most dangerous output in applied statistics.

:::

## Reading a regression honestly

Report coefficients with units, intervals, and the number of observations. Say what was controlled for and what was not. A coefficient is a conditional association, not a causal effect, unless the design supports causation — and an observational dataset almost never does.

:::practice
Fit a line by hand to the points (1, 2), (2, 3), (3, 5), (4, 4): compute x̄, ȳ, b, a. Then compute R². Check with a short Python script using only lists and arithmetic.
:::

:::resources
WATCH | Least squares and regression — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+least+squares+regression | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can derive the slope from covariance and variance.
- I know the normal equations and why the residual is orthogonal.
- I know R² never falls when features are added.
- I scale features before gradient descent.
- I state the assumptions before trusting an interval.
:::
