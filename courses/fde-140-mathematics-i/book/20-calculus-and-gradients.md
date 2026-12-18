# Derivatives, gradients, and following the slope

> A derivative answers "if I nudge this input, how much does the output move?" Every optimisation algorithm, every sensitivity analysis and every learning rate is a consequence of that question.

## The derivative as a rate

For a function f(x), the derivative is the limit of the difference quotient:

```
f'(x) = lim  (f(x + h) − f(x)) / h
       h→0
```

Geometrically, the slope of the tangent. Practically, the answer to "if x increases by a tiny amount, how much does f change?"

The rules you need, and no more, for most engineering:

| Rule | Form |
|---|---|
| power | d/dx xⁿ = n xⁿ⁻¹ |
| sum | (f + g)' = f' + g' |
| product | (fg)' = f'g + fg' |
| chain | d/dx f(g(x)) = f'(g(x)) · g'(x) |
| exponential | d/dx eˣ = eˣ |
| logarithm | d/dx ln x = 1/x |

The chain rule is the one that matters. It is how a computation with many layers gets differentiated, and it is the entire mechanism of backpropagation.

## Numerical derivatives, and when they lie

You can always approximate:

```python
def derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)
```

The central difference is more accurate than the forward one. But h is a compromise: too large and you measure curvature rather than slope; too small and floating-point cancellation destroys the answer. For `f(x) = x²` at x = 10⁶, `f(x+h) − f(x)` loses about ten significant digits. This is a preview of the numerical methods chapter: differencing is ill-conditioned.

Use numerical derivatives to check an analytic one, not to replace it. A quick test: compare your formula to the finite difference at a few points. If they disagree, one of them is wrong, and it is usually the formula.

## Partial derivatives and the gradient

With several inputs, differentiate with respect to one at a time, holding the others fixed. The vector of all partial derivatives is the **gradient**:

```
∇f = (∂f/∂x₁, ∂f/∂x₂, ..., ∂f/∂xₙ)
```

The gradient points in the direction of steepest increase. Therefore `−∇f` points downhill, and that is gradient descent:

```python
def gradient_descent(grad, x, lr=0.01, steps=1000):
    for _ in range(steps):
        x = [xi - lr * gi for xi, gi in zip(x, grad(x))]
    return x
```

Three things decide whether it works: the **learning rate**, the **shape of the function**, and the **scaling of the inputs**.

## The learning rate, concretely

Too small: it converges, eventually, and you waste an afternoon. Too large: it overshoots, oscillates, and diverges.

For `f(x) = x²`, the gradient is `2x`, and the update is `x ← x(1 − 2·lr)`. Convergence requires `|1 − 2·lr| < 1`, so `0 < lr < 1`. At `lr = 0.5` it reaches zero in one step; at `lr = 0.9` it oscillates but converges; at `lr = 1.1` it diverges. That arithmetic is worth doing by hand once, because it turns "tune the learning rate" from superstition into a stability condition.

In higher dimensions the condition depends on the curvature: convergence needs the rate below roughly `2 / L`, where L is the largest second derivative. Which is why features on wildly different scales — age in years, income in cents — make training unstable: the curvature in one direction is enormous compared with the other, and no single rate suits both. Standardising inputs is not cosmetic; it is what makes the condition number tolerable.

## Convex and not

A function is convex if the line between any two points lies above the graph. For convex functions, any local minimum is global, and gradient descent converges to it under mild conditions. Least squares, logistic regression and linear programming are convex.

Most interesting functions are not. Neural networks are wildly non-convex, and gradient descent finds a local minimum or a saddle that is good enough. That is why the field talks about initialisation, momentum, and restarts: with a non-convex surface, where you start and how you move matter.

The practical takeaway: if your problem is convex, use a solver with guarantees. If it is not, you are doing empirical optimisation, and you should measure rather than assume.

## The chain rule, mechanically

For `f(x) = (3x + 1)²`, let `u = 3x + 1`. Then `f = u²`, `df/du = 2u`, `du/dx = 3`, so `df/dx = 6(3x + 1)`.

For a composition of five functions, this becomes a product of five local derivatives. That is exactly what an autodiff library does: record each operation, then multiply the local derivatives backwards. You do not need to implement it to use it, but you do need to understand two consequences. **Vanishing gradients**: a product of many numbers below 1 tends to zero, so early layers learn nothing. **Exploding gradients**: a product of numbers above 1 grows without bound, so updates blow up. Both are chain-rule arithmetic, and both are fixed by architecture (residual connections, normalisation) or by clipping.

## Where an FDE meets this

**Sensitivity analysis.** "If the conversion rate drops 2%, what happens to the forecast?" is a derivative. Knowing whether the answer is 1% or 20% changes the decision, and often you can get it by measuring two nearby points rather than proving anything.

**Thresholds and tuning.** Every system has knobs whose effect is a curve, not a line. Finding the knee of that curve — where more resources stop helping — is an optimisation problem, and doing it by measuring is gradient descent with a noisy gradient.

**Metrics and monitoring.** Rates of change matter more than levels. A queue growing at 100 messages per minute will hit its limit in an hour; the absolute size tells you nothing. That derivative is the alert you actually want.

**Model behaviour.** When a feature "calls a model", understanding that outputs change continuously with inputs prevents the bug of assuming a clean threshold where none exists.

## Estimating a derivative from data

Real systems give you noisy samples. Three practical rules.

Use a **symmetric difference** over a meaningful interval, not an infinitesimal one: 5% either side of the current value, not 0.0001. You are measuring a trend, not a tangent.

**Average several measurements** at each point before differencing. Noise is amplified by subtraction, so measure enough to make the difference larger than the noise.

**Report the interval, not a single number.** "A 10% increase in batch size reduces latency by 4% ± 2%" is honest; "the derivative is −0.4" is not.

```python
def slope(f, x, rel=0.05, samples=5):
    lo = sum(f(x * (1 - rel)) for _ in range(samples)) / samples
    hi = sum(f(x * (1 + rel)) for _ in range(samples)) / samples
    return (hi - lo) / (2 * rel * x)
```

That function is ugly, empirical, and exactly what production capacity planning looks like.

:::practice "Differentiate, then check"
1. Differentiate `f(x) = x³ + 2x` by hand; verify with a central difference at x = 0, 1, −2.
2. Implement gradient descent on `f(x) = x²`. Try learning rates 0.01, 0.5, 0.9, 1.1; record the iteration count and whether it converges.
3. Repeat on `f(x, y) = x² + 100y²`. Explain why one learning rate struggles, then standardise the inputs and retry.
4. Compute the gradient of `f(x) = (3x + 1)²` by the chain rule and by autodiff (or a finite difference). Compare.
5. Measure the slope of a real quantity — response time vs concurrency — with the `slope` function above, and report an interval.
6. Construct a composition where the gradient vanishes, and one where it explodes, using repeated multiplication. Print the values.
:::

:::resources
WATCH | Derivatives, gradients, and following the slope — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+derivatives+gradients+following+slope | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can state the chain rule and use it on a three-layer composition.
- I know the stability condition for gradient descent and why feature scaling matters.
- I estimate real-world slopes with a symmetric difference and report an interval.
:::
