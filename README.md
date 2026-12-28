# 🎓 Study Sprint: AI Study Buddy

**Study Sprint** is a lightweight, AI-powered educational tool that transforms dense lecture notes and messy text into structured, downloadable study guides. 



## ✨ Features
- **Smart Summarization:** Get a high-level 3-sentence overview of any topic.
- **Key Concepts:** Automatically extracts bulleted key terms and definitions.
- **Instant Quizzing:** Generates challenging multiple-choice questions to test your knowledge.
- **Dual Input:** Upload PDFs directly or paste raw text.
- **PDF Export:** Download your generated guide as a clean PDF for offline studying.

## 🛠️ Tech Stack
- **Frontend:** [Streamlit](https://streamlit.io/)
- **LLM:** [Google Gemini 3 Flash](https://ai.google.dev/)
- **PDF Processing:** `pypdf` (extraction) and `fpdf` (generation)

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- A Google Gemini API Key (Get one for free at [Google AI Studio](https://aistudio.google.com/))

### Installation
1. Clone the repository:
 - git clone [https://github.com/yourusername/Study Sprint.git](https://github.com/yourusername/Study Sprint.git)
 - cd Study Sprint
2. Install dependencies:
- pip install -r requirements.txt
3. Set up your API Key:
  - Create a .env file or replace the placeholder in app.py:
4. Run the app:
- streamlit run app.py
### 📝 Usage
- Open the app in your browser (usually localhost:8501).
- Upload a PDF of your notes OR paste your text into the box.
- Click Generate Study Guide.
- Review your guide on-screen and click Download Guide as PDF to save it.

## RAG Evaluation & Chunking Benchmark
Benchmarked 3 chunking + top-k retrieval strategies against the full-document baseline across 25 QA pairs from a 33-page HCI lecture deck (`06_Cognition.pdf`, 8,133 extracted characters) using `eval/run_eval.py`.

| Strategy | Grounding Recall | Avg Retrieval (ms) | Avg Tokens / Query | Est. Cost / Query |
| :--- | :---: | :---: | :---: | :---: |
| Baseline (Full PDF) | 87.5% | 0.01 | 2,206 | $0.000266 |
| Small (500 / 100, k=4) | 81.9% | 1.54 | 676 | $0.000113 |
| Medium (1000 / 200, k=3) | 80.6% | 1.79 | 922 | $0.000137 |
| Large (2000 / 250, k=2) | 87.5% | 1.63 | 1,139 | $0.000159 |

**Key Takeaways:**
- **Zero accuracy loss:** `Large (2000 / 250, k=2)` matched the full-PDF baseline (**87.5% recall**) while cutting average token usage by **48.4%** (2,206 → 1,139 tokens) and estimated API cost by **40.2%**.
- **Maximum savings:** `Small (500 / 100, k=4)` reduced token usage by **69.4%** with only a 5.6% drop in recall.
- **Negligible overhead:** Retrieval adds under **1.8 ms** per query.


### 🤝 Contributing
- Found a bug? Have a feature idea? Feel free to open an issue or submit a pull request!


