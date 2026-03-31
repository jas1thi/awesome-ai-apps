"""
SkillMap - Interactive ML/AI Skill Tree Visualization
Inspired by video game skill trees but for your ML engineering journey.
Visual, interactive, tracks mastery, shows prerequisites.

Inspired by sdan's tviz (RL visualization dashboard) and
the learning optimization module in AutoScout.
"""
import json
from datetime import datetime, timezone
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

PROGRESS_FILE = DATA_DIR / "skill_progress.json"

# The complete ML/AI skill tree
SKILL_TREE = {
    "foundations": {
        "name": "Foundations",
        "color": "#6366f1",
        "x": 50, "y": 50,
        "skills": [
            {"id": "linear_algebra", "name": "Linear Algebra", "x": 0, "y": 0,
             "prereqs": [], "resources": ["3Blue1Brown", "MIT OCW 18.06"],
             "topics": ["Vectors", "Matrices", "Eigenvalues", "SVD"]},
            {"id": "probability", "name": "Probability & Stats", "x": 1, "y": 0,
             "prereqs": [], "resources": ["StatQuest", "Khan Academy"],
             "topics": ["Bayes Theorem", "Distributions", "Hypothesis Testing"]},
            {"id": "calculus", "name": "Calculus & Optimization", "x": 2, "y": 0,
             "prereqs": [], "resources": ["3Blue1Brown Essence of Calculus"],
             "topics": ["Derivatives", "Chain Rule", "Gradient", "Convexity"]},
            {"id": "python_ds", "name": "Python for Data Science", "x": 3, "y": 0,
             "prereqs": [], "resources": ["NumPy docs", "Pandas docs"],
             "topics": ["NumPy", "Pandas", "Matplotlib", "Scikit-learn"]},
        ],
    },
    "classical_ml": {
        "name": "Classical ML",
        "color": "#22c55e",
        "x": 50, "y": 200,
        "skills": [
            {"id": "supervised", "name": "Supervised Learning", "x": 0, "y": 0,
             "prereqs": ["linear_algebra", "probability"],
             "resources": ["Andrew Ng ML Course", "ISLR Book"],
             "topics": ["Linear Regression", "Logistic Regression", "SVM", "Decision Trees"]},
            {"id": "unsupervised", "name": "Unsupervised Learning", "x": 1, "y": 0,
             "prereqs": ["linear_algebra"],
             "resources": ["Scikit-learn docs"],
             "topics": ["K-Means", "PCA", "DBSCAN", "Hierarchical Clustering"]},
            {"id": "ensemble", "name": "Ensemble Methods", "x": 2, "y": 0,
             "prereqs": ["supervised"],
             "resources": ["XGBoost docs", "Kaggle tutorials"],
             "topics": ["Random Forest", "Gradient Boosting", "XGBoost", "Stacking"]},
            {"id": "evaluation", "name": "Model Evaluation", "x": 3, "y": 0,
             "prereqs": ["supervised"],
             "resources": ["Scikit-learn metrics"],
             "topics": ["Cross-Validation", "ROC/AUC", "Precision/Recall", "Bias-Variance"]},
        ],
    },
    "deep_learning": {
        "name": "Deep Learning",
        "color": "#ec4899",
        "x": 50, "y": 350,
        "skills": [
            {"id": "mlp", "name": "MLPs & Backprop", "x": 0, "y": 0,
             "prereqs": ["supervised", "calculus"],
             "resources": ["d2l.ai", "PyTorch tutorials"],
             "topics": ["Perceptrons", "Backpropagation", "Activation Functions", "Optimizers"]},
            {"id": "cnn", "name": "CNNs", "x": 1, "y": 0,
             "prereqs": ["mlp"],
             "resources": ["CS231n", "d2l.ai"],
             "topics": ["Convolution", "Pooling", "ResNet", "Transfer Learning"]},
            {"id": "rnn", "name": "RNNs & LSTMs", "x": 2, "y": 0,
             "prereqs": ["mlp"],
             "resources": ["Colah's LSTM blog", "d2l.ai"],
             "topics": ["Sequence Models", "LSTM Gates", "GRU", "Seq2Seq"]},
            {"id": "transformer", "name": "Transformers", "x": 3, "y": 0,
             "prereqs": ["mlp"],
             "resources": ["Attention Is All You Need", "Illustrated Transformer"],
             "topics": ["Self-Attention", "Multi-Head", "Positional Encoding", "BERT/GPT"]},
        ],
    },
    "llm_ai": {
        "name": "LLMs & AI",
        "color": "#f59e0b",
        "x": 50, "y": 500,
        "skills": [
            {"id": "llm_basics", "name": "LLM Fundamentals", "x": 0, "y": 0,
             "prereqs": ["transformer"],
             "resources": ["Andrej Karpathy lectures", "Hugging Face course"],
             "topics": ["Tokenization", "Pre-training", "Fine-tuning", "Prompting"]},
            {"id": "rlhf", "name": "RLHF & Alignment", "x": 1, "y": 0,
             "prereqs": ["llm_basics"],
             "resources": ["InstructGPT paper", "Anthropic research"],
             "topics": ["Reward Models", "PPO", "DPO", "Constitutional AI"]},
            {"id": "rag", "name": "RAG & Retrieval", "x": 2, "y": 0,
             "prereqs": ["llm_basics"],
             "resources": ["LangChain docs", "LlamaIndex docs"],
             "topics": ["Embeddings", "Vector DBs", "Chunking", "Hybrid Search"]},
            {"id": "agents", "name": "AI Agents", "x": 3, "y": 0,
             "prereqs": ["llm_basics", "rag"],
             "resources": ["Google ADK", "LangGraph", "AutoGPT"],
             "topics": ["Tool Use", "Planning", "Memory", "Multi-Agent"]},
        ],
    },
    "mlops": {
        "name": "MLOps & Production",
        "color": "#3b82f6",
        "x": 50, "y": 650,
        "skills": [
            {"id": "ml_pipeline", "name": "ML Pipelines", "x": 0, "y": 0,
             "prereqs": ["evaluation"],
             "resources": ["MLflow docs", "Kubeflow"],
             "topics": ["Feature Engineering", "Training Pipelines", "Experiment Tracking"]},
            {"id": "model_serving", "name": "Model Serving", "x": 1, "y": 0,
             "prereqs": ["ml_pipeline"],
             "resources": ["TorchServe", "TF Serving", "BentoML"],
             "topics": ["REST APIs", "Batch Inference", "Edge Deployment", "Quantization"]},
            {"id": "monitoring", "name": "ML Monitoring", "x": 2, "y": 0,
             "prereqs": ["model_serving"],
             "resources": ["Evidently AI", "Great Expectations"],
             "topics": ["Data Drift", "Model Decay", "A/B Testing", "Alerting"]},
            {"id": "system_design", "name": "ML System Design", "x": 3, "y": 0,
             "prereqs": ["ml_pipeline", "model_serving"],
             "resources": ["ML System Design Interview book"],
             "topics": ["Recommendation Systems", "Search Ranking", "Ad Prediction"]},
        ],
    },
}


def load_progress():
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text())
        except json.JSONDecodeError:
            pass
    return {}


def save_progress(progress):
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/tree")
def api_tree():
    """Get the full skill tree with progress."""
    progress = load_progress()
    tree_with_progress = {}

    for cat_id, category in SKILL_TREE.items():
        cat_data = {**category, "skills": []}
        for skill in category["skills"]:
            skill_data = {**skill}
            prog = progress.get(skill["id"], {})
            skill_data["status"] = prog.get("status", "locked")  # locked, in_progress, completed, mastered
            skill_data["mastery"] = prog.get("mastery", 0)  # 0-100
            skill_data["notes"] = prog.get("notes", "")
            skill_data["last_studied"] = prog.get("last_studied", "")

            # Check if prerequisites are met
            prereqs_met = all(
                progress.get(p, {}).get("status") in ("completed", "mastered")
                for p in skill["prereqs"]
            )
            if not skill["prereqs"]:
                prereqs_met = True

            skill_data["unlocked"] = prereqs_met
            if skill_data["status"] == "locked" and prereqs_met:
                skill_data["status"] = "available"

            cat_data["skills"].append(skill_data)
        tree_with_progress[cat_id] = cat_data

    return jsonify(tree_with_progress)


@app.route("/api/skill/<skill_id>", methods=["GET", "POST"])
def api_skill(skill_id):
    """Get or update a skill's progress."""
    progress = load_progress()

    if request.method == "POST":
        data = request.json
        progress[skill_id] = {
            "status": data.get("status", "in_progress"),
            "mastery": data.get("mastery", 0),
            "notes": data.get("notes", ""),
            "last_studied": datetime.now(timezone.utc).isoformat(),
        }
        save_progress(progress)
        return jsonify({"status": "ok"})

    return jsonify(progress.get(skill_id, {}))


@app.route("/api/stats")
def api_stats():
    progress = load_progress()
    total_skills = sum(len(cat["skills"]) for cat in SKILL_TREE.values())
    completed = sum(1 for p in progress.values() if p.get("status") in ("completed", "mastered"))
    in_progress = sum(1 for p in progress.values() if p.get("status") == "in_progress")
    mastered = sum(1 for p in progress.values() if p.get("status") == "mastered")

    return jsonify({
        "total_skills": total_skills,
        "completed": completed,
        "in_progress": in_progress,
        "mastered": mastered,
        "completion_pct": round(completed / max(total_skills, 1) * 100),
        "avg_mastery": round(
            sum(p.get("mastery", 0) for p in progress.values()) / max(len(progress), 1)
        ),
    })


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  SkillMap - ML/AI Skill Tree")
    print("  Track your learning journey visually")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5057\n")
    app.run(host="0.0.0.0", port=5057, debug=True)
