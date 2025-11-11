Here’s a **concise, implementation-ready plan** for developing and training the ScoreSense symbolic music LLM, formatted as a Markdown document you can drop directly into your repo (e.g., `DEVELOPMENT_PLAN.md`).

---

# 🧠 ScoreSense Development & Training Plan

## 1. Overview

ScoreSense extends its current modular system to train an LLM capable of **symbolic music cognition** — analyzing, comparing, and explaining melodies using four cognitive similarity metrics from *Cognition of Similarity Relationships* (Oxford Handbook).

---

## 2. Architecture Integration

**Modules to extend**

* `src/core/parser.py` – add canonicalization (voice reduction, interval/rhythm normalization).
* `src/core/feature_extractor.py` – add new extractors for contour, cadence, motive, and interval stats.
* `src/utils/similarity.py` – implement four metric heads (below).
* `src/utils/export.py` – extend to pair/triplet training data.
* `src/core/data_models.py` – define `PairExample`, `AlignmentTrace`, `EditOpsProfile`.

**Data flow**

1. Parse `.krn` files → extract symbolic sequences.
2. Compute feature vectors.
3. Normalize (`z_score`, min–max).
4. Compute similarity via multi-head model.
5. Export for ML training.

---

## 3. Similarity Heads (from the research framework)

| Head                               | Core Idea                       | Features / Ops                                        | Metric                      |     |    |     |    |     |   |
| ---------------------------------- | ------------------------------- | ----------------------------------------------------- | --------------------------- | --- | -- | --- | -- | --- | - |
| **Spatial**                        | Continuous feature geometry     | tempo, density, contour entropy, interval stats       | cosine / L2                 |     |    |     |    |     |   |
| **Feature-Set (Tversky)**          | Shared discrete features        | mode, cadence, contour patterns, motive n-grams       | α                           | A∩B | −β | A\B | −γ | B\A |   |
| **Transformation (Edit Distance)** | Minimal music edits             | substitute interval, consolidate, fragment, transpose | learned edit cost           |     |    |     |    |     |   |
| **Alignment**                      | Local/global sequence alignment | interval/rhythm tokens                                | Needleman–Wunsch / soft-DTW |     |    |     |    |     |   |

**Fusion:** 4-head weighted MLP combining all scores → final “ScoreSense Similarity”.

---

## 4. Data Preparation

### Dataset

* **Input:** Folk songs in **Kern notation**.
* **Positive pairs:** transposed or ornamented variants.
* **Negatives:** similar key/meter but low overlap.
* **Synthetic augmentations:** tempo scaling, interval shifts, note insertion/deletion.

### Exports

```bash
python main.py --themes-dir /path/to/folkdata --export pairs
```

Produces ML-ready CSV/Parquet with normalized vectors.

---

## 5. Training Pipeline

| Stage                            | Goal                           | Method                           |
| -------------------------------- | ------------------------------ | -------------------------------- |
| **1. Pretrain Symbolic Encoder** | Encode interval/rhythm tokens  | Transformer encoder (BERT-style) |
| **2. Multi-Head Supervision**    | Learn each similarity function | Contrastive + MSE per head       |
| **3. Fusion Training**           | Learn meta-similarity          | Margin-ranking loss              |
| **4. Evaluation**                | Retrieve similar tunes         | Recall@K, nDCG                   |

**Losses**

* Contrastive (spatial)
* Tversky regression (feature-set)
* Differentiable edit-distance ranking (transformation)
* Alignment similarity (alignment)
* Weighted fusion (meta)

---

## 6. Evaluation

* **IR Metrics:** Recall@K, nDCG (retrieval accuracy).
* **Qualitative:** alignment trace visualization & feature-overlap explanations.
* **Ablations:** disable heads to test cognitive contribution.

---

## 7. Development Steps (Concrete)

| Step | Task                                                  | File(s)                |
| ---- | ----------------------------------------------------- | ---------------------- |
| ✅ 1  | Extend Kern parser: extract melody, intervals, rhythm | `parser.py`            |
| ✅ 2  | Implement 4 new feature extractors                    | `feature_extractor.py` |
| ✅ 3  | Implement 4 similarity heads                          | `similarity.py`        |
| ✅ 4  | Add fusion MLP for final similarity                   | `similarity.py`        |
| ✅ 5  | Add pair/triplet exporter                             | `export.py`            |
| ✅ 6  | Implement `train_llm.py` for multi-head learning      | new                    |
| ✅ 7  | Integrate batch normalization + z-score scaling       | `normalization.py`     |
| ✅ 8  | Validate with demo corpus (folk songs)                | `Testing/final_similarity_demo.py`     |
| ✅ 9  | Evaluate on held-out tune families                    | `evaluation.py`        |

---

## 8. Timeline (8 Weeks)

| Week | Milestone                        |
| ---- | -------------------------------- |
| 1–2  | Data canon. + feature extraction |
| 3–4  | Implement 4 similarity heads     |
| 5–6  | Multi-head training setup        |
| 7    | Fusion and evaluation            |
| 8    | Explainability + documentation   |

---

## 9. Deliverables

* `train_llm.py` – full training script
* `similarity_heads.py` – modular metric heads
* `data/pairs_train.csv` – normalized training set
* `model_weights/` – pre-trained encoder + fusion model
* `notebooks/analysis.ipynb` – retrieval/evaluation demo

---

**Result:**
A symbolic-knowledge-aware LLM that evaluates, explains, and recommends melodies using cognitive similarity principles — fully integrated into ScoreSense’s modular framework.

---

Would you like me to generate the actual `.md` file (ready to download)?
