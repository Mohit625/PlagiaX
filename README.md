# PlagiaX

A plagiarism detection and rewriting system for Python and C++ code. Detects structural similarity between code submissions using multiple analysis engines, and rewrites flagged code using an LLM-backed transformation pipeline that generalises to unseen algorithms.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Next.js Frontend                        │
│  /upload   /detect   /rewrite                               │
│  Navbar · CodeEditor · ScoreMeter · DetectorGrid            │
│  DiffViewer · ReportPanel · TokenOverlap · ExplainPanel     │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP (localhost:3000 → 8000)
┌───────────────────────▼─────────────────────────────────────┐
│                    FastAPI Backend                           │
│  POST /upload   POST /detect   POST /rewrite                │
│  POST /validate GET  /rewrite/analytics                     │
└──────┬────────────────┬────────────────────────────────────-┘
       │                │
┌──────▼──────┐  ┌──────▼──────────────────────────────────┐
│  Detection  │  │           Rewrite Pipeline               │
│   Engines   │  │                                          │
│             │  │  Rule Transforms                         │
│ • Token     │  │    variable_rename, loop_for_to_while    │
│ • AST       │  │                                          │
│ • Embedding │  │  Phase 6 — Abstract Strategy Layer       │
│ • JPlag     │  │    Planner → selects top-2 families      │
│ • PDG       │  │    PromptBuilder → builds LLM prompt     │
│ • AI-Rewrite│  │    GroqLLMRewriter → calls Groq API      │
│             │  │    RetryLoop → up to 5 attempts          │
│  Fusion     │  │                                          │
│  (weighted) │  │  Validator → runs output, checks match   │
└─────────────┘  └──────────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│               SQLite Database (SQLAlchemy)                   │
│   submissions · comparisons · rewrites · reports            │
└─────────────────────────────────────────────────────────────┘
```

---

## Features

### Detection Engines

| Engine | What it measures |
|--------|-----------------|
| **Token similarity** | Shared token n-gram sequences (Jaccard overlap) |
| **AST similarity** | Tree-edit distance on parsed abstract syntax trees |
| **Embedding similarity** | Semantic equivalence via code embedding model (`st-codesearch-distilroberta-base`) |
| **JPlag** | Industry-standard structural plagiarism (vendored JAR, optional) |
| **PDG** | Program dependence graph isomorphism (optional) |
| **AI-Rewrite detector** | Flags submissions that look like LLM-generated rewrites of a known original |
| **Score Fusion** | Weighted combination of all active detectors; weights auto-calibrated from benchmark runs |

Risk levels: **safe** (< 0.50) · **suspicious** (0.50–0.80) · **high plagiarism** (> 0.80)

### Rewrite Pipeline (Phases 1–6)

The rewriter transforms flagged code so plagiarism detectors no longer flag it, while preserving identical output for all inputs.

**Phase 6 — Abstract Strategy Layer** (current)

Instead of recognising specific named algorithms, the planner detects *structural motifs* in the code and maps them to generalised transformation families. This allows it to handle unseen algorithms, not just memorised patterns.

**Structural motifs detected:**

`queue_frontier` · `stack_frontier` · `recursive_traversal` · `adjacency_access` · `visit_tracking` · `2d_dense_table` · `1d_dense_table` · `dict_cache` · `tuple_key_cache` · `preallocated_dense` · `sequential_dependency` · `sliding_window` · `eager_forward_fill` · `on_demand_recursive` · `sum_accumulator` · `product_accumulator` · `count_accumulator` · `extremum_tracker` · `conditional_accumulator` · `single_large_function` · `deep_nesting` · `many_params` · `repeated_calls`

**Transformation families:**

| Family | Priority | What it does | Subsumed concrete strategies |
|--------|----------|--------------|------------------------------|
| `TraversalTransform` | 0.95 | Converts BFS↔DFS, queue↔stack frontier, recursive↔iterative traversal | bfs_to_iterative_dfs, dfs_to_bfs, recursion_to_explicit_stack, union_find |
| `TabulationTransform` | 0.93 | Converts 2D DP→1D rolling, memo→tabulation, tabulation→memo | 2d_dp_to_1d_dp, recursive_dp_to_iterative_tabulation |
| `PrecomputeTransform` | 0.88 | Converts sliding window→scalar variables, on-demand recursion→eager forward fill | — |
| `ReductionTransform` | 0.82 | Converts accumulator loops→`sum()`/`reduce()`/`functools` | loop_accumulation_to_functional |
| `DecompositionTransform` | 0.70 | Splits large/deeply-nested/many-param functions into helper functions + classes | class_encapsulation |

**Planner hierarchy:**
1. Run all 5 families against the code
2. Pick top-2 by priority
3. Exclude concrete strategies subsumed by active families
4. Add at most 1 concrete strategy as supplement (only when fewer than 2 families fired)
5. Append generic fallbacks (function decomposition, data-structure swap)

**Retry loop:** up to 5 attempts, each excluded from the next cycle. Temperature rises 0.3 → 0.45 → 0.60 → 0.75 → 0.90 to escape local minima. Accepts when plagiarism score drops below 0.30.

---

## Project Structure

```
Plagiarism/
├── backend/
│   ├── app/
│   │   ├── api/main.py              # FastAPI routes
│   │   ├── config.py                # All config; loads .env
│   │   ├── schemas.py               # Pydantic request/response models
│   │   ├── parsers/                 # tree-sitter AST parsers (Python, C++)
│   │   ├── detectors/
│   │   │   ├── token_similarity.py
│   │   │   ├── ast_similarity.py
│   │   │   ├── embedding_detector.py
│   │   │   ├── jplag_detector.py
│   │   │   ├── pdg_detector.py
│   │   │   ├── ai_rewrite_detector.py
│   │   │   └── fusion.py            # Weighted score fusion
│   │   ├── rewriter/
│   │   │   ├── abstract_strategies.py  # Phase 6: 5 structural families
│   │   │   ├── strategies.py           # Phase 5: concrete algorithm strategies
│   │   │   ├── planner.py              # Selects families + supplements
│   │   │   ├── prompt_builder.py       # Builds LLM prompt with motifs
│   │   │   ├── llm_rewrite.py          # Groq API client
│   │   │   ├── transforms.py           # Rule-based transforms (no LLM)
│   │   │   ├── pipeline.py             # Single rewrite attempt
│   │   │   ├── retry.py                # Multi-attempt retry loop
│   │   │   └── analytics.py            # Rewrite job analytics
│   │   ├── validation/validator.py     # Runs code, checks output match
│   │   └── database/                   # SQLAlchemy models + CRUD
│   ├── tests/                          # 106 pytest tests across 8 files
│   ├── vendor/jplag/                   # Vendored JPlag JAR
│   ├── benchmark/                      # Weight calibration scripts
│   ├── .env                            # Local secrets (git-ignored)
│   └── requirements.txt
└── frontend/
    ├── app/
    │   ├── page.tsx                 # Home
    │   ├── upload/page.tsx          # File upload
    │   ├── detect/page.tsx          # Run detection
    │   └── rewrite/page.tsx         # Run rewriter
    ├── components/
    │   ├── Navbar.tsx
    │   ├── CodeEditor.tsx
    │   ├── ScoreMeter.tsx           # Risk gauge
    │   ├── DetectorGrid.tsx         # Per-engine score breakdown
    │   ├── DiffViewer.tsx           # Side-by-side original vs rewrite
    │   ├── ReportPanel.tsx
    │   ├── TokenOverlap.tsx
    │   └── ExplainabilityPanel.tsx
    └── lib/
        ├── api.ts                   # Typed API client
        └── types.ts                 # Shared TypeScript types
```

---

## Getting Started

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=qwen/qwen3-32b
```

Start the server:
```bash
uvicorn app.api.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

### Tests

```bash
cd backend
pytest tests/ -v
```

106 tests covering parsers, all 7 detectors, rewriter strategies (Phases 5 & 6), retry analytics, and API endpoints.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/upload` | Upload a source file; returns `submission_id` |
| `POST` | `/detect` | Compare two code refs; returns per-engine scores + fused verdict |
| `POST` | `/rewrite` | Rewrite code to reduce plagiarism score below 0.30 |
| `POST` | `/validate` | Run code against test cases; returns compile + output results |
| `GET`  | `/rewrite/analytics` | Aggregate stats across all rewrite jobs |
| `GET`  | `/health` | Server health check |

### `POST /detect` request

```json
{
  "source_a": { "code": "...", "language": "python" },
  "source_b": { "submission_id": "abc123" },
  "use_embedding": true,
  "use_jplag": false
}
```

### `POST /rewrite` request

```json
{
  "source": { "code": "...", "language": "python" },
  "use_llm": true,
  "test_cases": [
    { "stdin": "5", "expected_stdout": "25" }
  ]
}
```

### `POST /rewrite` response

```json
{
  "rewrite_id": "uuid",
  "success": true,
  "code": "...",
  "plagiarism_score": 0.28,
  "attempts": [
    {
      "attempt": 1,
      "llm_used": true,
      "strategies_used": ["traversal_transform", "decomposition_transform"],
      "plagiarism_score": 0.28,
      "compiled": true,
      "outputs_match": true
    }
  ],
  "analytics": { "compile_rate": 1.0, "validation_rate": 1.0 }
}
```

---

## Configuration

All values in `backend/.env` (env vars override defaults):

| Variable | Default | Description |
|----------|---------|-------------|
| `GROQ_API_KEY` | — | Required for LLM rewriting |
| `GROQ_MODEL` | `qwen/qwen3-32b` | Groq model ID |
| `GROQ_MAX_COMPLETION_TOKENS` | `4500` | Token budget per call |
| `PLAGIAX_DATABASE_URL` | `sqlite:///data/plagiax.db` | SQLAlchemy database URL |
| `JPLAG_JAR_PATH` | `vendor/jplag/jplag.jar` | Path to JPlag JAR |
| `EMBEDDING_MODEL_NAME` | `flax-sentence-embeddings/st-codesearch-distilroberta-base` | HuggingFace model |
