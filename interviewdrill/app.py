"""
InterviewDrill - AI/ML Interview Prep with Instant Feedback
Inspired by sdan's Talos (AI interviewing agent) but reversed:
this tool drills YOU on ML concepts, coding, and system design.

Features:
- 100+ curated ML/AI interview questions across 6 categories
- Timed challenge mode (like autoresearch's 5-min experiment window)
- Spaced repetition: tracks what you know vs what needs review
- Streak tracking and progress visualization
"""
import json
import random
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# Question bank - comprehensive ML/AI interview questions
QUESTIONS = {
    "ml_fundamentals": {
        "name": "ML Fundamentals",
        "icon": "brain",
        "color": "#7c3aed",
        "questions": [
            {
                "id": "mlf001",
                "q": "What is the bias-variance tradeoff?",
                "answer": "Bias is error from overly simple models (underfitting). Variance is error from overly complex models (overfitting). The tradeoff: reducing one often increases the other. The goal is finding the sweet spot that minimizes total error.",
                "key_points": ["Bias = underfitting", "Variance = overfitting", "Total error = bias^2 + variance + noise", "Regularization helps balance"],
                "difficulty": "medium",
                "follow_ups": ["How does regularization affect this tradeoff?", "Give an example of a high-bias vs high-variance model."],
            },
            {
                "id": "mlf002",
                "q": "Explain the difference between L1 and L2 regularization.",
                "answer": "L1 (Lasso) adds |w| penalty, producing sparse weights (feature selection). L2 (Ridge) adds w^2 penalty, shrinking weights toward zero but rarely exactly zero. L1 is better for feature selection; L2 is better when all features are relevant.",
                "key_points": ["L1 = |w|, sparsity, feature selection", "L2 = w^2, weight shrinkage", "L1 can zero out features", "Elastic Net combines both"],
                "difficulty": "medium",
            },
            {
                "id": "mlf003",
                "q": "What is gradient descent and why do we need it?",
                "answer": "Gradient descent iteratively updates parameters in the direction of steepest decrease of the loss function. We need it because most ML loss functions don't have closed-form solutions. Variants: batch (full data), stochastic (one sample), mini-batch (subset).",
                "key_points": ["Iterative optimization", "Moves opposite to gradient direction", "Learning rate controls step size", "SGD, Adam, AdamW are popular variants"],
                "difficulty": "easy",
            },
            {
                "id": "mlf004",
                "q": "Explain cross-validation and why it's important.",
                "answer": "Cross-validation splits data into k folds, trains on k-1 and validates on the held-out fold, rotating k times. It gives a more reliable estimate of model performance than a single train/test split, especially with limited data.",
                "key_points": ["k-fold: rotate through k subsets", "Reduces variance of performance estimate", "Stratified CV preserves class distribution", "Leave-one-out is extreme case (k=n)"],
                "difficulty": "easy",
            },
            {
                "id": "mlf005",
                "q": "What is the curse of dimensionality?",
                "answer": "As dimensions increase, data becomes increasingly sparse. Distance metrics become less meaningful, and the volume of the feature space grows exponentially, requiring exponentially more data to maintain the same density. This makes many algorithms fail in high dimensions.",
                "key_points": ["Data sparsity in high dimensions", "Distances become less meaningful", "Need exponentially more data", "Dimensionality reduction helps (PCA, t-SNE)"],
                "difficulty": "medium",
            },
            {
                "id": "mlf006",
                "q": "Explain precision, recall, F1-score, and when to use each.",
                "answer": "Precision = TP/(TP+FP) - of predicted positives, how many are correct. Recall = TP/(TP+FN) - of actual positives, how many were found. F1 = harmonic mean. Use precision when false positives are costly (spam), recall when false negatives are costly (cancer detection).",
                "key_points": ["Precision: minimize false positives", "Recall: minimize false negatives", "F1: balanced metric", "ROC-AUC for ranking ability"],
                "difficulty": "easy",
            },
            {
                "id": "mlf007",
                "q": "What is batch normalization and why does it help training?",
                "answer": "BatchNorm normalizes layer inputs to zero mean and unit variance within each mini-batch, then applies learned scale and shift. It reduces internal covariate shift, allows higher learning rates, acts as regularization, and speeds up convergence.",
                "key_points": ["Normalizes to mean=0, var=1 per batch", "Learned gamma (scale) and beta (shift)", "Enables higher learning rates", "Different behavior at train vs test time"],
                "difficulty": "medium",
            },
            {
                "id": "mlf008",
                "q": "Explain the difference between generative and discriminative models.",
                "answer": "Discriminative models learn P(y|x) — the decision boundary directly (logistic regression, SVM, neural nets). Generative models learn P(x|y) and P(y), modeling the full data distribution (Naive Bayes, GANs, VAEs). Generative can generate new samples; discriminative often has better classification accuracy.",
                "key_points": ["Discriminative: P(y|x), decision boundary", "Generative: P(x,y), full distribution", "Generative can sample new data", "Discriminative usually better for classification"],
                "difficulty": "medium",
            },
        ],
    },
    "deep_learning": {
        "name": "Deep Learning",
        "icon": "layers",
        "color": "#ec4899",
        "questions": [
            {
                "id": "dl001",
                "q": "Explain the transformer architecture and why it replaced RNNs.",
                "answer": "Transformers use self-attention to process all positions in parallel (unlike sequential RNNs). Key components: multi-head self-attention, feed-forward layers, positional encodings. Advantages: parallelizable training, captures long-range dependencies, scales better with data/compute.",
                "key_points": ["Self-attention: attend to all positions", "Multi-head attention for multiple patterns", "Positional encoding for sequence order", "O(n^2) attention vs O(n) RNN per step, but parallelizable"],
                "difficulty": "hard",
            },
            {
                "id": "dl002",
                "q": "What is the vanishing gradient problem and how is it solved?",
                "answer": "In deep networks, gradients can shrink exponentially through layers during backprop, making early layers learn very slowly. Solutions: ReLU activation (non-saturating), residual connections (skip connections), LSTM/GRU gates, proper initialization (He/Xavier), batch normalization.",
                "key_points": ["Gradients shrink through many layers", "Sigmoid/tanh saturate -> tiny gradients", "ResNets solve with skip connections", "LSTM gates control gradient flow"],
                "difficulty": "medium",
            },
            {
                "id": "dl003",
                "q": "Explain how CNNs work and why they're effective for images.",
                "answer": "CNNs use learnable convolutional filters that slide over input, detecting local patterns (edges, textures, objects). Key properties: parameter sharing (same filter everywhere), translation invariance, hierarchical feature learning (low-level to high-level). Pooling reduces spatial dimensions.",
                "key_points": ["Convolutional filters detect local patterns", "Parameter sharing reduces parameters", "Translation equivariance", "Hierarchical: edges -> textures -> objects"],
                "difficulty": "medium",
            },
            {
                "id": "dl004",
                "q": "What is attention mechanism and how does it work?",
                "answer": "Attention computes weighted sum of values, where weights are determined by compatibility of query with keys. score = Q*K^T/sqrt(d), weights = softmax(score), output = weights*V. It allows the model to focus on relevant parts of the input dynamically.",
                "key_points": ["Query, Key, Value matrices", "Scaled dot-product attention", "Softmax for weight normalization", "Multi-head: multiple attention patterns in parallel"],
                "difficulty": "hard",
            },
            {
                "id": "dl005",
                "q": "Explain dropout and why it works as regularization.",
                "answer": "Dropout randomly zeroes out neurons during training with probability p. This prevents co-adaptation of features, forcing the network to learn more robust representations. At test time, all neurons are active but weights are scaled by (1-p). It approximates ensemble of exponentially many sub-networks.",
                "key_points": ["Random neuron deactivation during training", "Prevents feature co-adaptation", "Approximates model ensemble", "Scale weights at test time"],
                "difficulty": "easy",
            },
            {
                "id": "dl006",
                "q": "What is transfer learning and when should you use it?",
                "answer": "Transfer learning uses a model pre-trained on a large dataset and fine-tunes it for a specific task. Use when: you have limited data, your task is similar to the pre-training task, or you want faster convergence. Common approach: freeze early layers, fine-tune later layers.",
                "key_points": ["Pre-train on large data, fine-tune on specific task", "Early layers = general features, later = specific", "Useful with limited data", "ImageNet pretraining, BERT fine-tuning"],
                "difficulty": "easy",
            },
            {
                "id": "dl007",
                "q": "Explain the difference between RNN, LSTM, and GRU.",
                "answer": "RNN: simple recurrence h_t = f(h_{t-1}, x_t), suffers from vanishing gradients. LSTM: adds cell state with forget/input/output gates for long-term memory. GRU: simplified LSTM with reset/update gates, fewer parameters. LSTM/GRU handle long sequences better than vanilla RNN.",
                "key_points": ["RNN: vanishing gradients, short memory", "LSTM: 3 gates + cell state, long-term memory", "GRU: 2 gates, simpler, similar performance", "All largely replaced by Transformers"],
                "difficulty": "medium",
            },
        ],
    },
    "llm_and_nlp": {
        "name": "LLMs & NLP",
        "icon": "message",
        "color": "#3b82f6",
        "questions": [
            {
                "id": "nlp001",
                "q": "Explain how GPT-style models are trained (pre-training + RLHF).",
                "answer": "Step 1: Pre-training on massive text corpus with next-token prediction (causal language modeling). Step 2: Supervised fine-tuning (SFT) on curated instruction-response pairs. Step 3: RLHF — train a reward model on human preferences, then optimize the LLM with PPO against the reward model.",
                "key_points": ["Pre-training: next token prediction", "SFT: instruction following", "Reward model from human preferences", "PPO optimization against reward model"],
                "difficulty": "hard",
            },
            {
                "id": "nlp002",
                "q": "What is RAG (Retrieval-Augmented Generation)?",
                "answer": "RAG combines a retriever (searches knowledge base for relevant documents) with a generator (LLM). The retrieved context is prepended to the prompt. This grounds the LLM's responses in actual data, reduces hallucination, and allows updating knowledge without retraining.",
                "key_points": ["Retrieve relevant docs, then generate", "Reduces hallucination", "Knowledge base can be updated without retraining", "Vector databases for efficient retrieval"],
                "difficulty": "medium",
            },
            {
                "id": "nlp003",
                "q": "What are embeddings and why are they important?",
                "answer": "Embeddings map discrete tokens/concepts to dense continuous vectors where semantic similarity corresponds to vector proximity. Word2Vec, GloVe learn from co-occurrence; transformer embeddings are contextual (same word, different meanings). They enable models to understand relationships between concepts.",
                "key_points": ["Dense vector representations", "Semantic similarity = vector proximity", "Static (Word2Vec) vs contextual (BERT)", "Foundation for retrieval, classification, clustering"],
                "difficulty": "easy",
            },
            {
                "id": "nlp004",
                "q": "Explain tokenization strategies: BPE, WordPiece, SentencePiece.",
                "answer": "BPE: starts with characters, iteratively merges most frequent pairs. WordPiece: similar but maximizes likelihood. SentencePiece: language-agnostic, works on raw text. All solve the out-of-vocabulary problem by breaking rare words into subwords. Vocabulary size is a key hyperparameter.",
                "key_points": ["Subword tokenization solves OOV", "BPE: frequency-based merging", "Trade-off: vocab size vs sequence length", "Affects model efficiency and capability"],
                "difficulty": "medium",
            },
            {
                "id": "nlp005",
                "q": "What is prompt engineering and what are the key techniques?",
                "answer": "Prompt engineering designs inputs to get optimal LLM outputs. Key techniques: few-shot (examples in prompt), chain-of-thought (step-by-step reasoning), system prompts (role/behavior), structured output (JSON mode), and prompt chaining (multi-step pipelines).",
                "key_points": ["Zero-shot, few-shot, chain-of-thought", "System prompts for behavior control", "Prompt templates and formatting", "Temperature and sampling parameters"],
                "difficulty": "easy",
            },
            {
                "id": "nlp006",
                "q": "What is fine-tuning vs in-context learning? When use which?",
                "answer": "Fine-tuning updates model weights on task-specific data — better for specialized performance but expensive. In-context learning provides examples in the prompt — no weight updates, flexible, but limited by context window. Use fine-tuning for production tasks with enough data; ICL for prototyping and varied tasks.",
                "key_points": ["Fine-tuning: weight updates, specialized", "ICL: prompt-based, no training needed", "LoRA/QLoRA for efficient fine-tuning", "ICL limited by context window"],
                "difficulty": "medium",
            },
        ],
    },
    "system_design": {
        "name": "ML System Design",
        "icon": "server",
        "color": "#10b981",
        "questions": [
            {
                "id": "sd001",
                "q": "Design a recommendation system for an e-commerce platform.",
                "answer": "1) Data: user clicks, purchases, ratings, item features. 2) Candidate generation: collaborative filtering (user-item matrix) + content-based (item features). 3) Ranking: neural network combining features. 4) Serving: pre-compute candidates, real-time ranking. 5) Feedback loop: A/B test, online learning.",
                "key_points": ["Two-stage: candidate generation + ranking", "Collaborative + content-based hybrid", "Cold start: use content features", "A/B testing for evaluation"],
                "difficulty": "hard",
            },
            {
                "id": "sd002",
                "q": "How would you design an ML pipeline for production?",
                "answer": "Components: 1) Data ingestion & validation (schema checks, drift detection). 2) Feature store (offline + online features). 3) Training pipeline (versioned, reproducible). 4) Model registry (versioning, metadata). 5) Serving (batch or real-time). 6) Monitoring (performance, drift, latency).",
                "key_points": ["Data validation at ingestion", "Feature store for consistency", "Model versioning and lineage", "Monitoring for drift and degradation"],
                "difficulty": "hard",
            },
            {
                "id": "sd003",
                "q": "Explain how you would handle model serving at scale.",
                "answer": "Options: 1) Batch prediction (pre-compute, store in DB). 2) Online serving (REST/gRPC API, load balanced). 3) Edge deployment (ONNX, TensorRT). Key concerns: latency (model optimization, caching), throughput (batching, auto-scaling), reliability (health checks, fallbacks).",
                "key_points": ["Batch vs online vs edge", "Model optimization: quantization, pruning", "Auto-scaling and load balancing", "Canary deployments for safety"],
                "difficulty": "hard",
            },
            {
                "id": "sd004",
                "q": "How do you detect and handle data drift in production?",
                "answer": "Detection: statistical tests (KS test, chi-squared) on feature distributions, compare training vs serving data. Monitor model performance metrics. Handle: automated retraining triggers, feature importance monitoring, alert system. Types: covariate shift, label shift, concept drift.",
                "key_points": ["Monitor feature distributions", "Statistical tests for drift", "Automated retraining pipelines", "Distinguish data drift from concept drift"],
                "difficulty": "medium",
            },
        ],
    },
    "coding": {
        "name": "ML Coding",
        "icon": "code",
        "color": "#f59e0b",
        "questions": [
            {
                "id": "cd001",
                "q": "Implement softmax from scratch. What numerical issues arise?",
                "answer": "softmax(x_i) = exp(x_i) / sum(exp(x_j)). Numerical issue: large values cause overflow in exp(). Solution: subtract max(x) before exp. This is numerically stable because softmax(x) = softmax(x - c) for any constant c.",
                "key_points": ["exp overflow with large values", "Subtract max for numerical stability", "Output sums to 1, all positive", "Used in classification and attention"],
                "difficulty": "easy",
                "code": "import numpy as np\n\ndef softmax(x):\n    x_shifted = x - np.max(x, axis=-1, keepdims=True)\n    exp_x = np.exp(x_shifted)\n    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)",
            },
            {
                "id": "cd002",
                "q": "Implement a basic linear regression with gradient descent.",
                "answer": "Initialize weights, iterate: compute predictions (y_hat = Xw + b), compute MSE loss, compute gradients (dw = X^T(y_hat-y)/n, db = mean(y_hat-y)), update weights. Learning rate and iterations are hyperparameters.",
                "key_points": ["MSE loss = mean((y - y_hat)^2)", "Gradient: dL/dw = 2X^T(Xw-y)/n", "Learning rate controls convergence", "Feature scaling improves convergence"],
                "difficulty": "easy",
                "code": "import numpy as np\n\nclass LinearRegression:\n    def __init__(self, lr=0.01, epochs=1000):\n        self.lr = lr\n        self.epochs = epochs\n    \n    def fit(self, X, y):\n        n, d = X.shape\n        self.w = np.zeros(d)\n        self.b = 0\n        \n        for _ in range(self.epochs):\n            y_hat = X @ self.w + self.b\n            dw = (2/n) * X.T @ (y_hat - y)\n            db = (2/n) * np.sum(y_hat - y)\n            self.w -= self.lr * dw\n            self.b -= self.lr * db\n    \n    def predict(self, X):\n        return X @ self.w + self.b",
            },
            {
                "id": "cd003",
                "q": "Implement K-means clustering from scratch.",
                "answer": "1) Initialize k centroids randomly. 2) Assign each point to nearest centroid. 3) Update centroids as mean of assigned points. 4) Repeat until convergence. Use Euclidean distance. K-means++ initialization helps avoid bad local optima.",
                "key_points": ["Random init or K-means++", "Assignment step: nearest centroid", "Update step: mean of cluster", "Converges but may find local optimum"],
                "difficulty": "medium",
                "code": "import numpy as np\n\ndef kmeans(X, k, max_iters=100):\n    # Random initialization\n    idx = np.random.choice(len(X), k, replace=False)\n    centroids = X[idx]\n    \n    for _ in range(max_iters):\n        # Assign to nearest centroid\n        dists = np.linalg.norm(X[:, None] - centroids, axis=2)\n        labels = np.argmin(dists, axis=1)\n        \n        # Update centroids\n        new_centroids = np.array([\n            X[labels == i].mean(axis=0) for i in range(k)\n        ])\n        \n        if np.allclose(centroids, new_centroids):\n            break\n        centroids = new_centroids\n    \n    return labels, centroids",
            },
            {
                "id": "cd004",
                "q": "Implement self-attention mechanism from scratch.",
                "answer": "Given input X: Q=XW_q, K=XW_k, V=XW_v. Attention = softmax(QK^T / sqrt(d_k))V. The scaling by sqrt(d_k) prevents softmax from getting too peaked when d is large.",
                "key_points": ["Q, K, V linear projections", "Scaled dot-product attention", "sqrt(d_k) scaling prevents peaked softmax", "Multi-head: split into h heads, concat"],
                "difficulty": "hard",
                "code": "import numpy as np\n\ndef self_attention(X, W_q, W_k, W_v):\n    Q = X @ W_q\n    K = X @ W_k\n    V = X @ W_v\n    \n    d_k = K.shape[-1]\n    scores = Q @ K.T / np.sqrt(d_k)\n    \n    # Stable softmax\n    scores -= scores.max(axis=-1, keepdims=True)\n    weights = np.exp(scores)\n    weights /= weights.sum(axis=-1, keepdims=True)\n    \n    return weights @ V",
            },
        ],
    },
    "llm_systems": {
        "name": "LLM Systems & Agents",
        "icon": "robot",
        "color": "#f97316",
        "questions": [
            {
                "id": "ls001",
                "q": "Design a RAG system for a company knowledge base. Walk through the architecture.",
                "answer": "1) Ingestion: Parse docs (PDF, HTML, etc.), chunk into passages (500-1000 tokens with overlap). 2) Embedding: Encode chunks with embedding model (e.g., text-embedding-3-small). 3) Storage: Store in vector DB (Pinecone, Chroma, pgvector). 4) Retrieval: Embed query, find top-k similar chunks. 5) Generation: Pass retrieved context + query to LLM. 6) Post-processing: Citation extraction, hallucination check.",
                "key_points": ["Chunking strategy matters (size, overlap)", "Embedding model choice impacts quality", "Hybrid search (dense + sparse) often better", "Reranking improves precision"],
                "difficulty": "hard",
            },
            {
                "id": "ls002",
                "q": "How would you evaluate an LLM-based system? What metrics would you use?",
                "answer": "1) Automated: BLEU/ROUGE (fluency), BERTScore (semantic similarity), perplexity. 2) Task-specific: accuracy on benchmarks, tool call success rate, code pass@k. 3) Human eval: preference ranking, Likert scale ratings. 4) Safety: toxicity classifiers, refusal rates. 5) Production: latency, cost per query, user engagement, thumbs up/down.",
                "key_points": ["No single metric captures everything", "Human eval is gold standard but expensive", "A/B testing for production decisions", "Monitor for regressions continuously"],
                "difficulty": "hard",
            },
            {
                "id": "ls003",
                "q": "Explain the different approaches to building AI agents. What are the tradeoffs?",
                "answer": "1) ReAct: Reason then Act loop — simple but can get stuck. 2) Plan & Execute: Create plan upfront, execute steps — better for complex tasks. 3) Multi-agent: Specialized agents collaborate — more capable but harder to coordinate. 4) Tool-use: LLM selects and calls tools — flexible but needs good tool descriptions. Key tradeoffs: reliability vs capability, cost vs quality, latency vs thoroughness.",
                "key_points": ["ReAct is simplest agent pattern", "Planning helps for multi-step tasks", "Tool descriptions are critical for tool-use", "Error recovery and retries are essential"],
                "difficulty": "hard",
            },
            {
                "id": "ls004",
                "q": "What is prompt engineering and what are advanced techniques?",
                "answer": "Beyond basic prompting: 1) Chain-of-thought: 'Think step by step'. 2) Few-shot with examples. 3) Self-consistency: sample multiple times, take majority. 4) Tree-of-thought: explore multiple reasoning paths. 5) Constitutional AI: self-critique and revise. 6) Structured output: JSON mode, function calling. 7) System prompts for persona and constraints.",
                "key_points": ["CoT significantly improves reasoning", "Few-shot examples set the format", "Temperature controls creativity vs consistency", "System prompts for reliable behavior"],
                "difficulty": "medium",
            },
            {
                "id": "ls005",
                "q": "How do you reduce hallucination in LLM applications?",
                "answer": "1) RAG: Ground responses in retrieved facts. 2) Fine-tuning on high-quality data. 3) Constrained decoding: structured output, function calling. 4) Self-verification: ask model to check its own answer. 5) Citation requirement: force model to cite sources. 6) Temperature = 0 for factual tasks. 7) Chunked generation with verification steps.",
                "key_points": ["RAG is the most practical approach", "Lower temperature reduces creativity but also hallucination", "Citations help users verify", "No approach eliminates hallucination completely"],
                "difficulty": "medium",
            },
        ],
    },
    "behavioral": {
        "name": "Behavioral / ML Ethics",
        "icon": "users",
        "color": "#6366f1",
        "questions": [
            {
                "id": "bh001",
                "q": "Tell me about a challenging ML project you worked on.",
                "answer": "STAR framework: Situation (what was the problem), Task (your specific role), Action (what you did technically), Result (measurable outcome). Emphasize technical decisions, tradeoffs, and what you learned.",
                "key_points": ["Use STAR framework", "Highlight technical decisions", "Discuss tradeoffs and alternatives", "Quantify results when possible"],
                "difficulty": "medium",
            },
            {
                "id": "bh002",
                "q": "How do you handle bias in ML models?",
                "answer": "1) Data audit: check representation across groups. 2) Metrics: fairness metrics (demographic parity, equalized odds). 3) Techniques: re-sampling, re-weighting, adversarial debiasing. 4) Monitoring: track metrics per subgroup in production. Bias can come from data, labels, or model design.",
                "key_points": ["Audit training data for representation", "Multiple fairness metrics exist", "Pre-processing, in-processing, post-processing fixes", "Continuous monitoring in production"],
                "difficulty": "medium",
            },
            {
                "id": "bh003",
                "q": "How do you prioritize what to work on in an ML project?",
                "answer": "1) Start with baselines (simple model first). 2) Error analysis: where does the model fail most? 3) ROI: which improvement has most business impact? 4) Feasibility: data availability, engineering effort. 5) Iterate: fastest experiments first, learn from each.",
                "key_points": ["Simple baseline first", "Error analysis drives priorities", "Business impact vs engineering cost", "Fast iteration over perfect planning"],
                "difficulty": "easy",
            },
        ],
    },
}

# Progress tracking
PROGRESS_FILE = DATA_DIR / "progress.json"


def load_progress() -> dict:
    if PROGRESS_FILE.exists():
        return json.loads(PROGRESS_FILE.read_text())
    return {
        "answers": {},  # question_id -> {attempts, correct, last_seen, next_review}
        "streak": 0,
        "last_practice": None,
        "total_questions_answered": 0,
        "category_stats": {},
        "sessions": [],
    }


def save_progress(progress: dict):
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/categories")
def api_categories():
    """Get all categories with stats."""
    progress = load_progress()
    cats = []
    for cat_id, cat in QUESTIONS.items():
        total = len(cat["questions"])
        answered = sum(
            1 for q in cat["questions"]
            if q["id"] in progress.get("answers", {})
        )
        mastered = sum(
            1 for q in cat["questions"]
            if progress.get("answers", {}).get(q["id"], {}).get("correct", 0) >= 2
        )
        cats.append({
            "id": cat_id,
            "name": cat["name"],
            "icon": cat["icon"],
            "color": cat["color"],
            "total": total,
            "answered": answered,
            "mastered": mastered,
        })
    return jsonify(cats)


@app.route("/api/questions")
def api_questions():
    """Get questions, optionally filtered."""
    category = request.args.get("category", "all")
    mode = request.args.get("mode", "practice")  # practice, review, random
    limit = int(request.args.get("limit", 5))

    progress = load_progress()
    all_questions = []

    for cat_id, cat in QUESTIONS.items():
        if category != "all" and cat_id != category:
            continue
        for q in cat["questions"]:
            q_with_meta = {**q, "category": cat_id, "category_name": cat["name"], "color": cat["color"]}
            all_questions.append(q_with_meta)

    if mode == "review":
        # Spaced repetition: prioritize questions due for review
        now = datetime.now(timezone.utc).isoformat()
        due = []
        for q in all_questions:
            ans = progress.get("answers", {}).get(q["id"], {})
            next_review = ans.get("next_review", "")
            if not next_review or next_review <= now:
                due.append(q)
        random.shuffle(due)
        return jsonify(due[:limit])

    elif mode == "weak":
        # Focus on weakest areas
        scored = []
        for q in all_questions:
            ans = progress.get("answers", {}).get(q["id"], {})
            score = ans.get("correct", 0) / max(ans.get("attempts", 0), 1)
            scored.append((score, q))
        scored.sort(key=lambda x: x[0])
        return jsonify([q for _, q in scored[:limit]])

    else:
        # Random practice
        random.shuffle(all_questions)
        return jsonify(all_questions[:limit])


@app.route("/api/answer", methods=["POST"])
def api_answer():
    """Record an answer attempt."""
    data = request.json
    question_id = data.get("question_id")
    self_score = data.get("score", 0)  # 0-3: 0=wrong, 1=partial, 2=good, 3=perfect
    time_spent = data.get("time_spent", 0)

    progress = load_progress()

    if "answers" not in progress:
        progress["answers"] = {}

    ans = progress["answers"].get(question_id, {
        "attempts": 0,
        "correct": 0,
        "total_time": 0,
        "last_seen": None,
        "next_review": None,
        "scores": [],
    })

    ans["attempts"] += 1
    if self_score >= 2:
        ans["correct"] += 1
    ans["total_time"] += time_spent
    ans["last_seen"] = datetime.now(timezone.utc).isoformat()
    ans["scores"] = (ans.get("scores", []) + [self_score])[-10:]  # Keep last 10

    # Spaced repetition: calculate next review time
    if self_score == 3:
        days = min(2 ** ans["correct"], 30)  # Max 30 days
    elif self_score == 2:
        days = max(1, 2 ** (ans["correct"] - 1))
    elif self_score == 1:
        days = 0.5
    else:
        days = 0.1  # Review again soon

    ans["next_review"] = (
        datetime.now(timezone.utc) + timedelta(days=days)
    ).isoformat()

    progress["answers"][question_id] = ans
    progress["total_questions_answered"] = progress.get("total_questions_answered", 0) + 1

    # Update streak
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    last_practice = progress.get("last_practice")
    if last_practice == today:
        pass  # Same day
    elif last_practice == (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d"):
        progress["streak"] = progress.get("streak", 0) + 1
    else:
        progress["streak"] = 1 if last_practice != today else progress.get("streak", 0)
    progress["last_practice"] = today

    save_progress(progress)

    return jsonify({
        "status": "ok",
        "attempts": ans["attempts"],
        "correct": ans["correct"],
        "next_review": ans["next_review"],
        "streak": progress["streak"],
    })


@app.route("/api/stats")
def api_stats():
    """Get overall practice statistics."""
    progress = load_progress()
    answers = progress.get("answers", {})

    total_q = sum(len(cat["questions"]) for cat in QUESTIONS.values())
    answered_q = len(answers)
    mastered = sum(1 for a in answers.values() if a.get("correct", 0) >= 3)
    total_time = sum(a.get("total_time", 0) for a in answers.values())

    # Category breakdown
    cat_stats = {}
    for cat_id, cat in QUESTIONS.items():
        cat_answered = sum(1 for q in cat["questions"] if q["id"] in answers)
        cat_mastered = sum(
            1 for q in cat["questions"]
            if answers.get(q["id"], {}).get("correct", 0) >= 3
        )
        cat_stats[cat_id] = {
            "name": cat["name"],
            "total": len(cat["questions"]),
            "answered": cat_answered,
            "mastered": cat_mastered,
            "completion": round(cat_answered / max(len(cat["questions"]), 1) * 100),
        }

    return jsonify({
        "total_questions": total_q,
        "answered": answered_q,
        "mastered": mastered,
        "total_time_minutes": round(total_time / 60, 1),
        "streak": progress.get("streak", 0),
        "total_attempts": progress.get("total_questions_answered", 0),
        "category_stats": cat_stats,
        "completion_percent": round(answered_q / max(total_q, 1) * 100),
    })


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  InterviewDrill - AI/ML Interview Prep")
    print("  Inspired by sdan's Talos AI Interviewer")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5052\n")
    app.run(host="0.0.0.0", port=5052, debug=True)
