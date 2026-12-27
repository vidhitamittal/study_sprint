import json
import sys
import time
from pathlib import Path
from typing import Dict, List

# Allow importing backend.py from the project root
sys.path.append(str(Path(__file__).resolve().parent.parent))
from pypdf import PdfReader
from backend import StudyBackend

# Gemini 3 Flash approximate pricing ($ per 1M tokens)
INPUT_COST_PER_1M = 0.10
OUTPUT_COST_PER_1M = 0.40

CONFIGS = [
    {"name": "Baseline (Full PDF)", "mode": "full"},
    {"name": "Small (500 / 100, k=4)", "mode": "chunk", "chunk_size": 500, "overlap": 100, "top_k": 4},
    {"name": "Medium (1000 / 200, wk=3)", "mode": "chunk", "chunk_size": 1000, "overlap": 200, "top_k": 3},
    {"name": "Large (2000 / 250, k=2)", "mode": "chunk", "chunk_size": 2000, "overlap": 250, "top_k": 2},
]


def load_pdf_text(pdf_path: str) -> str:
    """Matches StudyBackend.extract_pdf_text without triggering Streamlit cache warnings."""
    reader = PdfReader(pdf_path)
    return "".join([p.extract_text() for p in reader.pages if p.extract_text()])


def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start : start + chunk_size])
        start += chunk_size - overlap
    return chunks


def retrieve_top_k(query: str, chunks: List[str], top_k: int) -> List[str]:
    """Simple lexical overlap retriever. Swap for embeddings later if you want."""
    q_words = {w.strip(".,?!()").lower() for w in query.split() if len(w) > 2}
    scored = sorted(
        chunks,
        key=lambda c: sum(1 for w in q_words if w in c.lower()),
        reverse=True,
    )
    return scored[:top_k]


def evaluate_config(cfg: Dict, full_text: str, questions: List[Dict]) -> Dict:
    chunks = (
        chunk_text(full_text, cfg["chunk_size"], cfg["overlap"])
        if cfg["mode"] == "chunk"
        else [full_text]
    )

    total_latency_ms = 0.0
    total_in_tok = 0
    total_out_tok = 0
    keyword_hits = 0
    total_keywords = 0

    for item in questions:
        t0 = time.perf_counter()

        if cfg["mode"] == "full":
            context = full_text
        else:
            retrieved = retrieve_top_k(item["question"], chunks, cfg["top_k"])
            context = "\n---\n".join(retrieved)

        # Build the exact prompt using your StudyBackend.get_prompt method
        prompt = StudyBackend.get_prompt("📋 Comprehensive Summary", context)

        # --- OPTIONAL: plug in your real Gemini API call here ---
        # response = client.models.generate_content(model="gemini-...", contents=prompt)
        # answer = response.text
        # in_tok = response.usage_metadata.prompt_token_count
        # out_tok = response.usage_metadata.candidates_token_count
        answer = context  # Retrieval-only dry run (free, instant, deterministic)
        in_tok = len(prompt) // 4
        out_tok = 150
        # --------------------------------------------------------

        total_latency_ms += (time.perf_counter() - t0) * 1000
        total_in_tok += in_tok
        total_out_tok += out_tok

        for kw in item["expected_keywords"]:
            total_keywords += 1
            if kw.lower() in answer.lower():
                keyword_hits += 1

    n = len(questions)
    avg_in = total_in_tok / n
    avg_out = total_out_tok / n
    avg_cost = (avg_in / 1_000_000) * INPUT_COST_PER_1M + (avg_out / 1_000_000) * OUTPUT_COST_PER_1M

    return {
        "strategy": cfg["name"],
        "recall": round(100 * keyword_hits / max(total_keywords, 1), 1),
        "latency_ms": round(total_latency_ms / n, 2),
        "avg_tokens": round(avg_in + avg_out),
        "cost": avg_cost,
    }


def main():
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "eval/sample.pdf"
    questions_path = Path("eval/eval_questions.json")

    if not Path(pdf_path).exists():
        print(f"Missing PDF: {pdf_path}. Put a sample PDF there or pass its path as an arg.")
        sys.exit(1)

    full_text = load_pdf_text(pdf_path)
    questions = json.loads(questions_path.read_text())

    print(f"Loaded {pdf_path} ({len(full_text):,} chars) | {len(questions)} eval queries\n")
    print("| Strategy | Grounding Recall | Avg Retrieval (ms) | Avg Tokens / Query | Est. Cost / Query |")
    print("| :--- | :---: | :---: | :---: | :---: |")

    results = []
    for cfg in CONFIGS:
        res = evaluate_config(cfg, full_text, questions)
        results.append(res)
        print(
            f"| {res['strategy']} | {res['recall']}% | {res['latency_ms']} | "
            f"{res['avg_tokens']:,} | ${res['cost']:.6f} |"
        )

    baseline_tok = results[0]["avg_tokens"]
    best = min(results[1:], key=lambda r: r["avg_tokens"] if r["recall"] >= 70 else float("inf"))
    reduction = round(100 * (1 - best["avg_tokens"] / baseline_tok), 1)
    print(f"\nToken reduction ({best['strategy']} vs. Baseline): {reduction}%")


if __name__ == "__main__":
    main()
