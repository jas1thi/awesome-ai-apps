# AutoResearch Hub


![Screenshot](screenshot.png)
An autonomous AI research tool inspired by [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) loop pattern and [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps).

## The Concept

Karpathy's autoresearch runs an infinite loop: modify -> train -> evaluate -> keep/discard -> repeat.

This app applies the same pattern to **knowledge research**:
1. **Generate** initial research on your query
2. **Critique** - AI self-evaluates gaps and weaknesses (scores 1-10)
3. **Improve** - generates an enhanced version addressing all gaps
4. **Evaluate** - scores the improvement; keeps it only if better (discards regressions)
5. **Repeat** for N cycles

Each cycle produces a progressively better research report.

## Three Research Modes

| Mode | Use Case |
|------|----------|
| **Job Market Intel** | Research companies, roles, salary trends, interview prep |
| **AI/ML Learning Research** | Deep-dive any topic with code, math, and practice problems |
| **SaaS Idea Validator** | Validate startup ideas with market analysis and competitor research |

## Quick Start

```bash
cd autoresearch-hub
pip install -r requirements.txt
streamlit run app.py
```

Enter your OpenAI API key in the sidebar and start researching.

## Tech Stack

- **Streamlit** - UI framework
- **OpenAI GPT-4o** - Research LLM
- **Python** - Everything else

## Project Structure

```
autoresearch-hub/
  app.py              # Streamlit UI (3 research tabs + history)
  research_engine.py  # Core autoresearch loop engine
  requirements.txt    # Dependencies
  research_history/   # Saved research sessions (JSON)
  research_outputs/   # Exported markdown reports
```
