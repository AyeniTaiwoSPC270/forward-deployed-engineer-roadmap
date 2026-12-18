# Eigenvalues, PCA, and a reference

> An eigenvector is a direction the transformation cannot bend. Find those directions and a complicated matrix becomes simple.

## The definition

A non-zero vector v is an eigenvector of A with eigenvalue λ when

A v = λ v.

The transformation only stretches or flips v; it does not rotate it. The eigenvalue is the stretch factor: λ > 1 grows, 0 < λ < 1 shrinks, λ < 0 flips direction, λ = 0 collapses the direction entirely (which is why a zero eigenvalue means the matrix is singular).

## A 2 × 2 by hand

A = [[2, 1], [1, 2]].

Solve det(A − λI) = 0:

det [[2 − λ, 1], [1, 2 − λ]] = (2 − λ)² − 1 = λ² − 4λ + 3 = (λ − 1)(λ − 3).

λ₁ = 3, λ₂ = 1. For λ = 3: (A − 3I)v = 0 gives −v₁ + v₂ = 0, so v = (1, 1). For λ = 1: v₁ + v₂ = 0, so v = (1, −1).

The matrix stretches (1, 1) by 3, keeps (1, −1) fixed, and mixes everything else. Those two directions are the natural axes of the transformation.

## Properties worth knowing

- The trace equals the sum of eigenvalues; the determinant equals their product. Both are useful checks.
- A symmetric matrix has real eigenvalues and orthogonal eigenvectors. This is the spectral theorem, and it is why covariance matrices behave so well.
- Diagonalisation: A = V Λ V⁻¹, with eigenvectors as columns of V. Then A^k = V Λ^k V⁻¹, which is how you compute powers without multiplying repeatedly.
- Eigenvalues of a covariance matrix are variances; the corresponding eigenvectors are directions in feature space.

## PCA in five steps

Principal component analysis finds the directions of greatest variance in centred data.

1. **Centre** each feature: subtract its mean.
2. **Scale** if features have different units (divide by standard deviation).
3. **Covariance matrix** C = (1/(n−1)) XᵀX, of shape d × d.
4. **Eigendecomposition** C = V Λ Vᵀ; sort eigenvalues descending.
5. **Project** the data onto the top k eigenvectors: Z = X V_k.

The columns of Z are the principal components. The fraction of variance explained by component i is λᵢ / Σ λⱼ.

## What PCA is and is not

It is a linear, unsupervised rotation. It finds directions that maximise variance, which is not the same as directions that predict a target. A component with small variance can be highly predictive (rare but important signal), and PCA will discard it.

It is sensitive to scaling: standardise or a feature measured in cents will dominate one measured in dollars. It is sensitive to outliers, because variance is a squared quantity. And it assumes the structure is linear — a curved manifold is not captured by a rotation.

For visualisation, two components are often enough to see clusters. For modelling, the number of components is a choice: keep enough to explain a target fraction (say 95%), or choose by cross-validation on the downstream task.

:::box note "PCA and leakage"

Fit PCA on the training set only, then apply the same centring, scaling, and eigenvectors to validation and test data. Fitting on the full dataset leaks information and produces optimistic results that do not survive deployment.

:::

## Reference

### Probability

| Quantity | Formula |
|---|---|
| Complement | P(not A) = 1 − P(A) |
| Union | P(A ∪ B) = P(A) + P(B) − P(A ∩ B) |
| Conditional | P(A \| B) = P(A ∩ B)/P(B) |
| Bayes | P(B \| A) = P(A \| B)P(B)/P(A) |
| Total probability | P(A) = Σ P(A \| Bᵢ)P(Bᵢ) |
| Binomial | C(n,k) p^k (1−p)^{n−k} |
| Poisson | e^{−λ} λ^k / k! |
| Normal density | (1/(σ√(2π))) e^{−(x−μ)²/(2σ²)} |

### Expectation and inference

| Quantity | Formula |
|---|---|
| Variance | E[X²] − (E[X])² |
| Covariance | E[XY] − E[X]E[Y] |
| Correlation | Cov/(σ_X σ_Y) |
| Standard error | σ/√n |
| CI for mean | X̄ ± z σ/√n |
| Wilson lower/upper | see Chapter 7 |
| Sample size | n ≈ (zσ/h)² |

### Linear algebra

| Quantity | Formula |
|---|---|
| Dot product | Σ xᵢyᵢ |
| Cosine | (x·y)/(‖x‖‖y‖) |
| Projection | ((x·y)/(y·y)) y |
| 2×2 inverse | (1/(ad−bc)) [[d,−b],[−c,a]] |
| Normal equations | XᵀX β = Xᵀy |
| R² | 1 − SSE/SST |
| Eigen | det(A − λI) = 0, Av = λv |

### Glossary

**Basis** — independent vectors that span a space.
**Condition number** — amplification of relative error by a matrix.
**Eigenvector** — direction preserved by a transformation.
**Estimator** — a rule for guessing a parameter from data.
**Homoscedasticity** — constant error variance.
**Null space** — inputs mapped to zero.
**Over-dispersion** — variance greater than the mean, for counts.
**Posterior** — belief after evidence.
**Prior** — belief before evidence.
**Rank** — dimension of a matrix's output.
**Regularisation** — a penalty on model complexity.
**Standard error** — standard deviation of an estimator.
**Tail** — the far end of a distribution, where incidents live.

:::resources
WATCH | Eigenvalues, PCA, and a reference — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+eigenvalues+pca+reference | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can compute a 2 × 2 eigen-decomposition by hand.
- I know PCA is variance, not prediction.
- I fit preprocessing on training data only.
- I can name the five PCA steps in order.
- I use the reference tables when I am tired.
:::
