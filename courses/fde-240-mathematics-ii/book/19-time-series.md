# Time series: trends, seasons, and the baseline

> Every metric you will ever report is a time series. Most arguments about whether something changed are arguments about what the baseline should have been.

## The four components

A time series is usually decomposed into:

**Trend**: the slow direction, over months or years.

**Seasonality**: a repeating pattern with a fixed period — daily, weekly, annual.

**Cycle**: a longer fluctuation without a fixed period, like an economic cycle.

**Noise**: what remains.

```
y(t) = trend(t) + seasonal(t) + noise(t)        (additive)
y(t) = trend(t) × seasonal(t) × noise(t)        (multiplicative)
```

Use multiplicative when the seasonal swing grows with the level — retail revenue at Christmas doubles a large base and a small one proportionally, so the pattern is multiplicative.

A quick decomposition in pure Python:

```python
def moving_average(xs, window):
    out = []
    for i in range(len(xs)):
        lo = max(0, i - window // 2)
        hi = min(len(xs), i + window // 2 + 1)
        out.append(sum(xs[lo:hi]) / (hi - lo))
    return out

def seasonal_means(xs, period):
    buckets = [[] for _ in range(period)]
    for i, x in enumerate(xs):
        buckets[i % period].append(x)
    return [sum(b) / len(b) if b else 0 for b in buckets]
```

The moving average is the trend; subtracting it and averaging by period gives the seasonal shape. Ten lines, and it answers most "is this normal?" questions.

## Baselines, and why "last week" is usually wrong

The comparison you choose determines the conclusion. Four baselines, each valid in different circumstances.

**Same time last week** for daily data with a weekly cycle. Monday compares with Monday.

**Same time last year** for annual seasonality. Retail, education, anything weather-dependent.

**A forecast from the pre-change period** for evaluating a change. Comparing post-change with pre-change is confounded by whatever else moved.

**A control group** for experiments. The only baseline that handles confounding properly, and the reason A/B tests exist.

The trap is choosing the baseline after seeing the data, which is how a flat week becomes a 30% improvement. Fix the baseline before you look, and state it in the report.

## Stationarity, in practical terms

Many methods assume the series is stationary: constant mean and variance over time. Real metrics rarely are.

Two transformations that help.

**Differencing.** Model the change, not the level: `y'(t) = y(t) − y(t−1)`. This removes a linear trend.

**Log transform.** Stabilises variance when the series grows multiplicatively, and turns a multiplicative seasonal pattern into an additive one.

```python
def diff(xs):
    return [b - a for a, b in zip(xs, xs[1:])]
```

A simple test of stationarity: split the series into halves and compare means and variances. If they differ substantially, transform before fitting anything that assumes constancy.

## Smoothing, and the lag it costs

A moving average is a low-pass filter. It removes noise and also removes signal: a 7-day average lags the true change by about 3 days and smears a one-day spike over a week.

Exponential smoothing weights recent points more:

```
s(t) = α · y(t) + (1 − α) · s(t−1)
```

Small α is smoother and laggier; large α is noisier and faster. For alerting, this matters: a 5-minute average delays detection by minutes, and a 1-minute average pages on noise. The right window is a decision about which error you prefer, made explicitly.

## Forecasting, honestly

Three tiers, in increasing complexity and fragility.

**Naive**: tomorrow equals today, or equals the same day last week. Embarrassingly strong on business metrics, and the baseline any model must beat.

**Decomposition plus a trend**: estimate trend and seasonality, project the trend, add the season. Good for stable series over short horizons.

**Statistical models** (ARIMA, exponential smoothing with trend and season) or gradient-boosted trees with lag features. Better when the series is long and stable.

**Neural sequence models** are rarely worth it for a single business metric. They need a lot of data, they are hard to debug, and they usually lose to a well-tuned simple model on short horizons.

Always evaluate against the naive baseline. A model that beats naive by 3% may not justify its operational cost, and a model that loses to naive is worse than doing nothing.

## Evaluation, with time on your side

Never split a time series randomly. Random splits leak the future into the training set, and the resulting error estimate is optimistic in a way that is invisible until deployment.

Use **walk-forward validation**: train on the first n points, predict the next k, roll forward, repeat. Report the error per horizon, because a model that is accurate one step ahead may be useless ten steps ahead.

```python
def walk_forward(xs, fit_predict, train=30, horizon=1):
    errors = []
    for i in range(train, len(xs) - horizon + 1):
        pred = fit_predict(xs[i - train:i], horizon)
        errors.append(abs(pred - xs[i + horizon - 1]))
    return sum(errors) / len(errors)
```

Metrics: MAE for interpretability, RMSE when large errors matter more, MAPE only when the series never approaches zero (it explodes otherwise). Report the error in the units of the decision: "±8 tickets per day" is more useful than "MAPE 12%".

## Anomaly detection on a series

The practical recipe, in order:

1. **Remove the seasonal pattern** by comparing with the same period last week or last day.
2. **Compute a robust baseline** — median and MAD, not mean and standard deviation, because the anomalies themselves distort the mean.
3. **Set a threshold in robust units**: `|x − median| > k · MAD`, with k around 4–6.
4. **Require persistence**: two consecutive points, or a sustained deviation, to avoid paging on a single spike.
5. **Suppress known events**: deploys, promotions, holidays, batch jobs.

The single most common failure is a threshold tuned on a quiet period that pages constantly during the next busy one. Seasonality-aware baselines fix most of it; a suppress list fixes the rest.

## Why an FDE should care

You will be asked "is this normal?" more than any other analytical question. The answer requires a baseline, a seasonal adjustment, and an honest statement of variance. That is three paragraphs of arithmetic, and it is the difference between a decision and a feeling.

:::practice "Decompose one metric"
1. Take 90 days of a daily metric (real or generated). Plot it. Identify the trend and the weekly pattern by eye.
2. Fit a 7-day moving average and subtract it. Average the residual by weekday.
3. Compare the last 7 days with the same weekdays four weeks earlier. State whether the change exceeds the noise.
4. Fit naive and seasonal-naive forecasts; compute MAE on a walk-forward split.
5. Build an anomaly detector with median and MAD on the seasonally adjusted series. Count the alerts and inspect them.
6. Write the three-sentence answer to "is this normal?" with the baseline named.
:::

:::resources
WATCH | Time series: trends, seasons, and the baseline — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+time+series+trends+seasons+baseline | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I choose the baseline before looking, and I name it in the report.
- I adjust for seasonality before calling something an anomaly or a change.
- I evaluate forecasts walk-forward, against naive.
:::
