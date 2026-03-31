"""
AutoResearch Engine
Implements the Karpathy Loop pattern for knowledge research:
  1. Generate initial research based on query
  2. Self-critique: identify gaps, weak areas, missing details
  3. Improve: fill gaps with deeper research
  4. Evaluate: score the improvement (keep or discard)
  5. Repeat for N cycles

Each cycle builds on the best result so far, just like autoresearch
keeps improvements and discards regressions.
"""

import json
from openai import OpenAI


class AutoResearchEngine:
    def __init__(self, api_key: str, model: str = "anthropic/claude-sonnet-4.6"):
        self.client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
        self.model = model

    def _call_llm(self, system: str, user: str, temperature: float = 0.7) -> str:
        """Single LLM call."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=4096,
        )
        return response.choices[0].message.content

    def _call_llm_json(self, system: str, user: str, temperature: float = 0.3) -> dict:
        """LLM call expecting JSON output."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system + " Respond in valid JSON."},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=2048,
        )
        return json.loads(response.choices[0].message.content)

    def _initial_research(self, query: str, system_context: str) -> str:
        """Cycle 0: Generate initial research."""
        system = (
            f"{system_context}\n\n"
            "You are in the INITIAL RESEARCH phase. Produce a comprehensive, well-structured "
            "research report on the topic. Use markdown formatting with clear headers, bullet points, "
            "and sections. Be specific and detailed, not generic. Include concrete examples, "
            "data points, and actionable insights wherever possible."
        )
        return self._call_llm(system, query, temperature=0.7)

    def _critique(self, query: str, current_result: str) -> dict:
        """Self-critique: identify gaps and score current result."""
        system = (
            "You are a research quality evaluator. Analyze the research report and identify:\n"
            "1. Missing information or gaps\n"
            "2. Areas that are too vague or generic\n"
            "3. Claims that need more evidence or specifics\n"
            "4. Structural improvements needed\n"
            "5. An overall quality score from 1-10\n\n"
            "Respond in JSON format with keys: "
            "'score' (int 1-10), 'gaps' (list of strings), 'weak_areas' (list of strings), "
            "'improvement_suggestions' (list of strings)"
        )
        user = (
            f"Original query: {query}\n\n"
            f"Current research report:\n{current_result}"
        )
        return self._call_llm_json(system, user)

    def _improve(self, query: str, current_result: str, critique: dict, system_context: str) -> str:
        """Improve the research based on critique."""
        gaps = "\n".join(f"- {g}" for g in critique.get("gaps", []))
        weak = "\n".join(f"- {w}" for w in critique.get("weak_areas", []))
        suggestions = "\n".join(f"- {s}" for s in critique.get("improvement_suggestions", []))

        system = (
            f"{system_context}\n\n"
            "You are in the IMPROVEMENT phase of an autonomous research loop. "
            "You have a current research report and a critique of it. "
            "Your job is to produce an IMPROVED version that addresses ALL the identified gaps "
            "and weaknesses. The improved version should be a complete, standalone report "
            "(not just patches). Keep everything good from the original and add/improve "
            "where the critique identified issues."
        )
        user = (
            f"Original query: {query}\n\n"
            f"Current report:\n{current_result}\n\n"
            f"--- CRITIQUE (score: {critique.get('score', '?')}/10) ---\n\n"
            f"Gaps:\n{gaps}\n\n"
            f"Weak areas:\n{weak}\n\n"
            f"Improvement suggestions:\n{suggestions}\n\n"
            "Now produce the IMPROVED report. Make it comprehensive and specific."
        )
        return self._call_llm(system, user, temperature=0.6)

    def research_loop(
        self,
        query: str,
        system_context: str,
        num_cycles: int = 3,
        status_callback=None,
        log_callback=None,
    ) -> str:
        """
        The Karpathy Loop for research:
        - Generate initial result
        - For each cycle: critique -> improve -> evaluate
        - Keep improvements, discard regressions
        - Return the best result
        """
        def log(msg):
            if log_callback:
                log_callback(msg)

        def status(msg):
            if status_callback:
                status_callback(msg)

        # --- Cycle 0: Initial Research ---
        status("Cycle 0: Generating initial research...")
        log("Starting initial research...")
        best_result = self._initial_research(query, system_context)
        best_score = 0

        log("Initial research complete. Starting improvement loop...")

        # --- Improvement Cycles ---
        for cycle in range(1, num_cycles + 1):
            status(f"Cycle {cycle}/{num_cycles}: Self-critiquing...")
            log(f"\n**Cycle {cycle}/{num_cycles}**")

            # Critique current best
            try:
                critique = self._critique(query, best_result)
                current_score = critique.get("score", 5)
                log(f"- Current score: {current_score}/10")
                log(f"- Gaps found: {len(critique.get('gaps', []))}")
                log(f"- Weak areas: {len(critique.get('weak_areas', []))}")
            except Exception as e:
                log(f"- Critique failed: {e}. Skipping cycle.")
                continue

            # If already scoring high and no gaps, we can stop early
            if current_score >= 9 and not critique.get("gaps"):
                log("- Score >= 9 with no gaps. Research is solid!")
                best_score = current_score
                break

            # Improve
            status(f"Cycle {cycle}/{num_cycles}: Improving research...")
            log("- Generating improved version...")
            try:
                improved = self._improve(query, best_result, critique, system_context)
            except Exception as e:
                log(f"- Improvement failed: {e}. Keeping current version.")
                continue

            # Evaluate improvement
            status(f"Cycle {cycle}/{num_cycles}: Evaluating improvement...")
            try:
                new_critique = self._critique(query, improved)
                new_score = new_critique.get("score", 5)
                log(f"- New score: {new_score}/10")
            except Exception:
                new_score = current_score + 1  # Assume improvement if we can't evaluate
                log(f"- Evaluation failed. Assuming improvement (score: {new_score}).")

            # Keep or discard (the Karpathy decision)
            if new_score >= current_score:
                best_result = improved
                best_score = new_score
                log(f"- **KEEP** (score {current_score} -> {new_score})")
            else:
                log(f"- **DISCARD** (score dropped {current_score} -> {new_score})")
                best_score = current_score

        status(f"Research complete! Final score: {best_score}/10")
        log(f"\n**Research complete.** Final score: {best_score}/10 after {num_cycles} cycles.")

        return best_result
