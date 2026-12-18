# Life in high dimensions

> In two and three dimensions, intuition is a reliable guide. In 768, it is actively misleading, and every embedding, recommender and vector search you build lives there.

## The counter-intuitive facts

Three results, each of which breaks a 3D habit.

**Almost all the volume is near the surface.** For a ball of radius r in d dimensions, the fraction of volume within 1% of the surface is `1 − 0.99^d`. At d = 768, that is 0.9995. A high-dimensional ball is essentially all shell.

**Random vectors are almost orthogonal.** Draw two random unit vectors in d dimensions. Their dot product has mean 0 and standard deviation `1/√d`. At d = 768, the SD is about 0.036, so |cosine| exceeds 0.1 with probability under 0.6%. In high dimensions, "random" means "perpendicular", which is why nearest-neighbour search is hard: everything is far from everything.

**Distances concentrate.** The ratio between the farthest and nearest of n random points tends to 1 as d grows. The contrast that makes nearest-neighbour meaningful in 2D disappears, and that is the curse of dimensionality in its practical form.

```python
import random, math
def rand_unit(d, rng):
    v = [rng.gauss(0, 1) for _ in range(d)]
    n = math.sqrt(sum(x*x for x in v))
    return [x / n for x in v]
```

## What this does to similarity

Cosine similarity is the standard measure for embeddings:

```
cos(a, b) = a·b / (|a| |b|)
```

It ignores magnitude, which is usually right: the length of an embedding often reflects frequency or confidence, not meaning. Euclidean distance on normalised vectors ranks identically to cosine, which is why `IndexFlatIP` on normalised vectors is the common configuration.

But the concentration means the absolute value of a similarity is not interpretable across models. A cosine of 0.8 may be excellent for one embedding model and meaningless for another, because the baseline similarity of unrelated items differs. Always compare against a baseline: the similarity of random pairs from your own corpus.

## Why nearest-neighbour search needs an index

Exact search over n vectors costs O(n·d) per query. With a million 768-dimensional vectors, that is 768 million multiplications per query, which is too slow for interactive use.

Approximate nearest neighbour (ANN) indexes trade a little recall for a lot of speed. Four families.

**HNSW** builds a navigable small-world graph; it is the default for most vector databases because it offers excellent recall at high speed, at the cost of memory.

**IVF** clusters vectors and searches only the nearest clusters; fast, and it needs training on a representative sample.

**Product quantisation** compresses vectors into codes, trading accuracy for memory. Useful when the corpus is enormous and RAM is the constraint.

**LSH** hashes similar vectors to the same buckets; simple, with weaker recall in practice.

The parameters that matter: `M` and `efConstruction` for HNSW, `nlist` and `nprobe` for IVF. Raising them improves recall and costs latency and memory. The right values are found by measuring recall against exact search on a sample — never by taking a default on faith.

## Measuring recall properly

An ANN index is only useful if you know what it misses. The procedure:

1. Take 1,000 real queries.
2. Compute exact top-10 by brute force.
3. Compute approximate top-10.
4. Recall@10 = average fraction of the exact neighbours found.

```python
def recall_at_k(exact, approx, k=10):
    hits = sum(len(set(e[:k]) & set(a[:k])) for e, a in zip(exact, approx))
    return hits / (len(exact) * k)
```

Target 0.95 or better for most applications. Report the latency at that recall, not the latency of the fastest configuration. An index tuned for speed with recall 0.6 will produce visibly worse search results, and the bug report will say "search is bad" rather than "recall is low".

## Dimensionality reduction

Two reasons to reduce: storage and speed, and visualisation.

**PCA** finds the directions of greatest variance. Standardise features first, centre the data, take the top k eigenvectors of the covariance matrix. The explained variance ratio tells you how much you kept. For embeddings, PCA is often unnecessary because the model's dimensions are already dense; for tabular features, it is a reasonable first compression.

**Random projection** preserves distances approximately with a random matrix (the Johnson–Lindenstrauss lemma). Cheaper than PCA and surprisingly effective; the number of dimensions needed is logarithmic in the number of points, not linear.

**UMAP and t-SNE** are for visualisation only. They distort global distances, they are stochastic, and clusters that look separated may not be. Never make a decision from a t-SNE plot; use it to generate hypotheses, then verify with numbers.

## The embedding-specific traps

**Normalisation.** If you use cosine, normalise once at write time and once at query time, or you will mix metrics and get inconsistent results. Store the normalised vector.

**Model version.** Embeddings from different model versions are not comparable. Changing the model requires re-embedding the entire corpus, which is a migration, not a config change. Version the model in the index name.

**Chunking.** For text, the chunk size determines what a vector represents. Too large and the vector is an average of several ideas; too small and it lacks context. Overlapping chunks and a parent-document reference are the usual compromise.

**Hybrid search.** Dense vectors capture meaning; keyword search captures exact terms, names and codes. Combining them with reciprocal rank fusion is usually better than either alone, and it is the single biggest quality improvement in most retrieval systems.

## The one-page summary

- In high dimensions, random vectors are near-orthogonal and distances concentrate.
- Compare similarities against a baseline from your own data, never across models.
- Use an ANN index, and measure recall against exact search before trusting it.
- Normalise consistently, version the model, and re-embed as a migration.
- Combine dense and lexical retrieval; neither alone is enough.

None of this requires deep mathematics. It requires abandoning the 3D picture and trusting the measurements, which is the same discipline as the rest of this course.

:::practice "See the concentration for yourself"
1. Generate 1,000 random unit vectors in 2D, 10D and 768D. Compute the distribution of pairwise cosine similarity and plot a histogram.
2. Compute the mean and standard deviation of the similarity at each dimension. Explain the trend.
3. Take 500 embeddings (or random vectors) and compute exact top-10 for 50 queries. Then approximate with a simple clustering index and measure recall@10.
4. Normalise a set of vectors and show that cosine and Euclidean rankings are identical.
5. Run PCA on tabular data and plot the cumulative explained variance. Choose k for 90%.
6. Take a t-SNE plot and a numeric cluster summary of the same data. Note where they disagree.
:::

:::resources
WATCH | Life in high dimensions — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+life+high+dimensions | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I compare similarity scores against a baseline from the same corpus and model.
- I measure ANN recall against exact search before trusting an index.
- I treat an embedding model change as a re-indexing migration.
:::
