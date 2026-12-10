# AI & Analytics Model Documentation — Kyndryl MIVOP

MIVOP uses a **hybrid intelligence architecture** that never relies solely on an LLM:

1. **Deterministic Rules & Calculations**:
   - Batch failure rates, ABEND detection (`S0C7`, `S322`, `U4038`), and 4HRA peak-window overlap.
   - Transparent financial formulas in `value_engine.py` with `"Insufficient data to calculate"` guards.
2. **Statistical & ML Methods**:
   - **OLS Linear Regression** (`numpy.polyfit`) for batch elapsed-duration creep and 12-month MSU capacity forecasting (requires ≥ 6 monthly points).
   - **TF-IDF + Cosine Similarity** (`scikit-learn`) for incident clustering (threshold ≥ 0.52) and RAG chunk retrieval (threshold ≥ 0.08).
3. **LLM Provider Abstraction (`ai_provider.py`)**:
   - Supports `demo` (deterministic fallback), `openai`, and `ollama`.
   - When no external API key is configured, MIVOP runs in **clearly labelled Demo Mode** and never fabricates LLM responses.
4. **Epistemic Tagging**:
   - Every finding is tagged as `Verified Fact`, `Analytical Inference`, or `AI Hypothesis`, with confidence score and mandatory human validation steps.
