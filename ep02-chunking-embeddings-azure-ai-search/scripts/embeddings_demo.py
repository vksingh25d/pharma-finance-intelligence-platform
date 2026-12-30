"""Embeddings and similarity metrics on Contoso Pharma sentences."""
import numpy as np

from pharma_ai.embeddings.embedder import (cosine_similarity, dot_product, euclidean_distance, get_embedder,
                                           manhattan_distance)

SENTENCES = [
    "ALX-101 reduced lung fibrosis in the preclinical model.",
    "The kinase inhibitor slowed scarring of lung tissue.",
    "Invoice INV-90342 from Fibrotech Labs is on hold.",
]

embedder = get_embedder()
vectors = embedder.embed(SENTENCES)
print(f"model dimensions : {vectors.shape[1]}")
print(f"vector norm      : {np.linalg.norm(vectors[0]):.4f} (L2-normalised)")
print(f"first 6 values   : {[round(float(v), 4) for v in vectors[0][:6]]}\n")
print(f"{'pair':<10}{'cosine':>9}{'dot':>9}{'euclid':>9}{'manhattan':>11}")
for i, j in [(0, 1), (0, 2), (1, 2)]:
    a, b = vectors[i], vectors[j]
    print(f"S{i + 1} vs S{j + 1}  {cosine_similarity(a, b):>9.3f}{dot_product(a, b):>9.3f}"
          f"{euclidean_distance(a, b):>9.3f}{manhattan_distance(a, b):>11.3f}")
