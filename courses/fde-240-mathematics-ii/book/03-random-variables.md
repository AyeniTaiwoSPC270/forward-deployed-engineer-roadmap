# Random variables

> A random variable is a function from outcomes to numbers. Once it is a number, you can add it, average it, and plot it.

The sample space is often awkward — a sequence of coin flips, a customer's journey, a failure mode. A random variable X maps each outcome to a real number, and that number is what we summarise.

## Discrete variables

A discrete random variable takes countably many values, each with a probability mass function (pmf):

p(x) = P(X = x), with p(x) ≥ 0 and Σ p(x) = 1.

The cumulative distribution function (CDF) is F(x) = P(X ≤ x) = Σ_{t ≤ x} p(t). It is non-decreasing, goes from 0 to 1, and answers "at most" questions directly.

Example: X = number of failed requests in a batch of 10, each failing independently with probability 0.05. Then P(X = 0) = 0.95¹⁰ ≈ 0.599, P(X = 1) = 10 × 0.05 × 0.95⁹ ≈ 0.315, and the CDF at 1 is about 0.914.

## Continuous variables

A continuous variable has a probability density function f(x) with f(x) ≥ 0 and ∫ f = 1. The probability of an exact value is zero; only intervals have probability:

P(a ≤ X ≤ b) = ∫ₐᵇ f(x) dx.

The CDF is F(x) = ∫_{−∞}ˣ f(t) dt, and f = F′ where F is differentiable. This is why "the probability of exactly 5.000 seconds" is meaningless for a continuous latency, while "between 4.9 and 5.1" is not.

:::box note "Density is not probability"

A density can exceed 1. A uniform distribution on [0, 0.5] has density 2 everywhere. Only the integral over an interval is a probability. Reading a density value as a probability is a common and silent error, especially when comparing models.

:::

## Transformations

If Y = g(X), the distribution of Y is not g applied to the distribution of X. For a monotone increasing g:

F_Y(y) = P(g(X) ≤ y) = P(X ≤ g⁻¹(y)) = F_X(g⁻¹(y)).

For a decreasing g, the inequality flips. For densities, f_Y(y) = f_X(g⁻¹(y)) |d/dy g⁻¹(y)| — the Jacobian term accounts for how the transformation stretches or compresses the axis.

The practical version: squaring a standard normal gives a chi-squared variable, not a normal one; exponentiating a normal gives a log-normal, which is why latency and income are modelled that way. Functions change shape, and the shape is the point.

## Joint distributions

Two variables can be described together by a joint pmf p(x, y) or density f(x, y). The marginals are sums or integrals over the other variable:

p_X(x) = Σ_y p(x, y), f_X(x) = ∫ f(x, y) dy.

Independence means the joint factorises: p(x, y) = p_X(x) p_Y(y) for all x, y. Equivalently, the conditional equals the marginal.

A joint distribution carries more than the two marginals: it carries the dependence. The same marginals can produce a joint where X and Y move together, move oppositely, or are unrelated. That is the whole subject of covariance, and the reason scatter plots beat summary statistics.

## A variable you will meet constantly

The indicator variable I_A is 1 if event A occurs and 0 otherwise. Its expectation is P(A), and it turns counting problems into sums of indicators. "Expected number of collisions" becomes "sum over pairs of P(pair collides)", with no independence needed — linearity of expectation does not care.

This trick is worth internalising now. It is the reason the birthday approximation works, the reason hash collision bounds are easy, and the reason most "expected number of…" interview questions have a three-line answer.

## Reading a distribution in practice

When you meet a new variable, ask:

1. **Discrete or continuous?** Determines pmf versus density.
2. **What is the support?** Where is the probability non-zero? Latency is positive; a count is a non-negative integer.
3. **What is the shape?** Symmetric, skewed, bounded, heavy-tailed?
4. **What is the CDF at interesting points?** P(X ≤ 0), P(X > threshold), the median.
5. **How was it measured?** Truncation and censoring change the distribution you observe, not just the one you model.

The last question is the one that ruins analyses: a latency distribution measured only on successful requests is not the latency distribution of all requests, because the slow ones timed out and disappeared from the sample.

:::practice
Take a variable from a system you know (request duration, order value, number of retries). Write its support, sketch its density or pmf from memory, then pull real data if you can and compare. Note the shape difference — especially the tail.
:::

:::resources
WATCH | Random variables — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+random+variables | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can write a pmf and check that it sums to 1.
- I know density is not probability.
- I can compute a CDF value and read it as "at most".
- I know that transforming a variable changes its shape.
- I ask what the measurement process removed from the sample.
:::
