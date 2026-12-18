# Vectors, distance, projection

> A dataset is a cloud of vectors. Most of machine learning is geometry with a loss function attached.

## Vectors as data

A vector is an ordered list of numbers: x = (x₁, x₂, …, x_d) ∈ ℝ^d. A row of a dataset is a vector of features; a column is a vector of observations. Both views are used constantly, and confusing them is the most common shape error in code.

Operations are componentwise:

- addition: (x + y)ᵢ = xᵢ + yᵢ
- scalar multiplication: (αx)ᵢ = αxᵢ
- dot product: x · y = Σ xᵢ yᵢ

## Norms

The Euclidean norm (L2) is ‖x‖ = √(x · x). It is the length of the arrow from the origin.

The Manhattan norm (L1) is ‖x‖₁ = Σ |xᵢ|. The max norm (L∞) is max |xᵢ|.

Which norm you use changes what "close" means, and therefore what a model considers a good fit:

- **L2** penalises large deviations heavily (squared), so it is sensitive to outliers.
- **L1** penalises all deviations proportionally, so it is robust to outliers and produces sparse solutions (the basis of Lasso).
- **L∞** cares only about the worst dimension.

A distance is a norm of a difference: d(x, y) = ‖x − y‖. K-means uses L2, k-medians uses L1, and the choice is a statement about what kind of error you care about.

## Dot product and angle

x · y = ‖x‖ ‖y‖ cos θ.

So cos θ = (x · y) / (‖x‖ ‖y‖): the cosine similarity. It measures direction, ignoring magnitude. Two documents of different lengths can be "similar" if they use words in the same proportions; two vectors pointing the same way with different lengths have cosine 1.

This is why embeddings are compared with cosine similarity: the direction encodes meaning, and the length often encodes frequency or confidence, which you may not want to matter.

Orthogonality: x · y = 0. The vectors carry no shared component. In statistics, orthogonal features are uncorrelated (after centering), which is why orthogonal designs are so clean.

:::box warn "Cosine similarity is not distance"

Cosine similarity is in [−1, 1]; 1 is identical direction, 0 is orthogonal, −1 is opposite. It is not a metric (it violates the triangle inequality), so it should not be fed to algorithms that assume a metric. Use 1 − cos θ if you need a distance-like quantity.

:::

## Projection

The projection of x onto the direction of y is

proj_y(x) = ((x · y) / (y · y)) y.

The scalar (x · y)/(y · y) is how many copies of y you need; the vector is that scaled y. The residual x − proj_y(x) is orthogonal to y — the closest point on the line spanned by y, in the L2 sense.

This one formula is the engine of least squares (Chapter 11), of PCA (Chapter 12), and of every "explain x using y" calculation you will do. If you understand projection, regression is not a new topic; it is this formula applied to a matrix of features.

## Bases and coordinates

A set of vectors is a basis if every vector in the space can be written as a unique linear combination of them. The standard basis in ℝ² is e₁ = (1, 0), e₂ = (0, 1). Any pair of non-parallel vectors is also a basis.

Coordinates are relative to a basis. The same point has different coordinates in different bases, and changing basis is how you simplify a problem: in the right basis, a transformation that looked like a shear becomes a scale, and a regression that looked coupled becomes independent.

Orthonormal bases (unit length, mutually orthogonal) are the best kind, because coordinates are just dot products: if u₁…u_d are orthonormal, x = Σ (x · uᵢ) uᵢ. No matrix inversion required.

## Standardisation

Features with different units are not comparable under L2. A feature measured in thousands dominates one measured in fractions purely because of scale. Standardising — subtract the mean, divide by the standard deviation — puts every feature on the same footing:

z = (x − μ) / σ.

Do this before any distance-based method (k-NN, k-means, PCA) and before regularised regression. Do not do it blindly for tree-based models, which are scale-invariant.

:::practice
Take three 2-D points and compute the projection of the first onto the direction of the second by hand. Then compute the cosine similarity between the first and third. Check both in Python with no libraries beyond the standard one.
:::

:::resources
WATCH | Vectors, distance, projection — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+vectors+distance+projection | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I know the difference between L1, L2, and L∞.
- I can compute cosine similarity and say what it ignores.
- I can project a vector onto another by hand.
- I standardise features before distance-based methods.
- I know what a basis is and why orthonormal is convenient.
:::
