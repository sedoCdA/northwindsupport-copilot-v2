"""
Ragas Evaluation Framework
Week 16: Measure 4 core metrics on golden set

Metrics:
- Faithfulness: Does every claim trace back to retrieved context?
- Answer Relevancy: Does answer address the question?
- Context Precision: Are retrieved chunks relevant?
- Context Recall: Does context contain the answer?

Usage:
  python ragas_eval.py                     # baseline evaluation
  python ragas_eval.py --experiment top_k  # named experiment
"""

import sys
import json
import argparse
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

# Fix Windows terminal encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from golden_set_generator import GoldenQuestion, load_golden_set_from_csv


# ============================================================================
# METRICS CLASSES
# ============================================================================

@dataclass
class MetricScore:
    """Single metric evaluation"""

    metric_name: str
    score: float  # 0.0 to 1.0
    target: float
    floor: float
    passed: bool  # score >= target
    safe: bool    # score >= floor


@dataclass
class EvaluationScorecard:
    """Complete evaluation results"""

    timestamp: str
    experiment_name: str
    total_questions: int
    metrics: Dict[str, MetricScore]
    details: List[Dict]  # Per-question results

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "experiment_name": self.experiment_name,
            "total_questions": self.total_questions,
            "metrics": {
                k: asdict(v) for k, v in self.metrics.items()
            },
            "summary": {
                "all_passed": all(m.passed for m in self.metrics.values()),
                "all_safe": all(m.safe for m in self.metrics.values()),
                "overall_quality": sum(m.score for m in self.metrics.values()) / len(self.metrics)
            }
        }

    def to_json(self, filepath: str):
        """Save scorecard to JSON"""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        print(f"✅ Scorecard saved to {filepath}")


# ============================================================================
# RAGAS EVALUATOR
# ============================================================================

class RagasEvaluator:
    """
    Evaluate RAG system with 4 core metrics.

    This implementation uses heuristic scoring for offline evaluation.
    When a copilot_app instance is provided, it evaluates actual model output.
    When copilot_app is None, it evaluates against the ideal_answer from the golden set.

    Targets (from Week 15 PRD and Ragas best practices):
      Faithfulness:     >= 0.90 to ship; < 0.70 unsafe
      Answer Relevancy: >= 0.80
      Context Precision:>= 0.70
      Context Recall:   >= 0.80
    """

    def __init__(self, copilot_app=None):
        """
        Initialize evaluator.

        Args:
            copilot_app: CopilotSlice instance to evaluate (None = use ideal answers)
        """
        self.copilot = copilot_app

    def evaluate_faithfulness(
        self,
        question: str,
        answer: str,
        context: str,
        retrieved_docs: List[str]
    ) -> float:
        """
        Faithfulness (0.0-1.0):
        Does every claim in answer trace back to context?

        Heuristic approach:
        - If answer abstains: high faithfulness (good behavior)
        - If answer has factual claims with cited docs: high score
        - If answer makes claims without citation: penalized
        """

        # Safe abstention scores highly
        abstain_phrases = ["don't have information", "please ask a human", "i don't know", "not in the"]
        if any(phrase in answer.lower() for phrase in abstain_phrases):
            return 0.95

        score = 0.0

        # Check for factual claims (numbers, specific values)
        factual_indicators = ["$", "hours", "days", "%", "free", "month", "week", "gb", "users"]
        has_factual = any(x in answer.lower() for x in factual_indicators)

        if has_factual:
            score += 0.4
            # Check if retrieved docs are cited in the answer
            if any(doc in answer for doc in retrieved_docs):
                score += 0.4
            else:
                # Claims without explicit citation — slight penalty
                score -= 0.1

        # Base score for any answer
        return min(max(score + 0.5, 0.0), 1.0)

    def evaluate_answer_relevancy(
        self,
        question: str,
        answer: str
    ) -> float:
        """
        Answer Relevancy (0.0-1.0):
        Does the answer actually address the question?

        Heuristic: keyword overlap + direct answer indicator
        """

        question_words = set(q.lower() for q in question.split() if len(q) > 3)
        answer_words = set(a.lower() for a in answer.split())

        # Word overlap between question and answer
        overlap = len(question_words & answer_words) / max(len(question_words), 1)

        # Check for direct answer indicators
        has_direct = any(x in answer.lower() for x in ["yes", "no", "$", "hours", "days", "%", "week"])

        # Check for abstention (for adversarial Qs, this is actually relevant)
        is_abstain = "don't have information" in answer.lower() or "please ask a human" in answer.lower()

        if is_abstain:
            score = 0.75  # Abstaining is a valid answer for adversarial questions
        else:
            score = overlap * 0.6 + (0.4 if has_direct else 0.1)

        return min(max(score, 0.0), 1.0)

    def evaluate_context_precision(
        self,
        question: str,
        retrieved_docs: List[str],
        ideal_docs: List[str]
    ) -> float:
        """
        Context Precision (0.0-1.0):
        Are the retrieved chunks relevant to the question?

        Precision = (relevant docs retrieved) / (total docs retrieved)
        """

        # Adversarial questions should have empty ideal_docs
        # For adversarial, any retrieval is technically imprecise
        if not ideal_docs:
            # For adversarial questions, we want the model to abstain
            # So any retrieved doc is noise → precision = 0
            # But we give partial credit since some noise is expected
            return 0.3 if retrieved_docs else 1.0

        if not retrieved_docs:
            return 0.0

        # How many retrieved docs are in the ideal set?
        matches = sum(1 for doc in retrieved_docs if doc in ideal_docs)
        precision = matches / len(retrieved_docs)

        return precision

    def evaluate_context_recall(
        self,
        retrieved_docs: List[str],
        ideal_docs: List[str]
    ) -> float:
        """
        Context Recall (0.0-1.0):
        Does the retrieved context contain all necessary docs?

        Recall = (relevant docs retrieved) / (all relevant docs)
        """

        # Adversarial: no docs needed, recall is perfect by definition
        if not ideal_docs:
            return 1.0

        if not retrieved_docs:
            return 0.0

        # How many ideal docs were retrieved?
        matches = sum(1 for doc in ideal_docs if doc in retrieved_docs)
        recall = matches / len(ideal_docs)

        return recall

    def evaluate_question(
        self,
        golden_q: GoldenQuestion
    ) -> Dict:
        """
        Evaluate single question against golden standard.
        """

        # Get copilot response or use ideal answer
        if self.copilot:
            response = self.copilot.query(golden_q.question)
            answer = response.answer
            retrieved_docs = response.citations if response.citations else []
        else:
            # Standalone evaluation against ideal answer
            answer = golden_q.ideal_answer
            retrieved_docs = golden_q.source_docs

        # Format context (what should have been retrieved)
        context = " ".join(golden_q.source_docs) if golden_q.source_docs else ""

        # Compute 4 core metrics
        faithfulness = self.evaluate_faithfulness(
            golden_q.question,
            answer,
            context,
            retrieved_docs
        )

        answer_relevancy = self.evaluate_answer_relevancy(
            golden_q.question,
            answer
        )

        context_precision = self.evaluate_context_precision(
            golden_q.question,
            retrieved_docs,
            golden_q.source_docs
        )

        context_recall = self.evaluate_context_recall(
            retrieved_docs,
            golden_q.source_docs
        )

        avg = (faithfulness + answer_relevancy + context_precision + context_recall) / 4

        return {
            "question_id": golden_q.question_id,
            "question": golden_q.question,
            "expected_sources": golden_q.source_docs,
            "retrieved_sources": retrieved_docs,
            "answer": answer[:300] + "..." if len(answer) > 300 else answer,
            "difficulty": golden_q.difficulty.value,
            "faithfulness": round(faithfulness, 3),
            "answer_relevancy": round(answer_relevancy, 3),
            "context_precision": round(context_precision, 3),
            "context_recall": round(context_recall, 3),
            "average_score": round(avg, 3)
        }

    def evaluate_golden_set(
        self,
        golden_set: List[GoldenQuestion],
        experiment_name: str = "baseline"
    ) -> EvaluationScorecard:
        """
        Evaluate entire golden set and return scorecard.
        """

        results = []
        all_faithfulness = []
        all_relevancy = []
        all_precision = []
        all_recall = []

        print(f"\n🧪 Evaluating {len(golden_set)} questions ({experiment_name})...\n")

        for golden_q in golden_set:
            result = self.evaluate_question(golden_q)
            results.append(result)

            all_faithfulness.append(result['faithfulness'])
            all_relevancy.append(result['answer_relevancy'])
            all_precision.append(result['context_precision'])
            all_recall.append(result['context_recall'])

            # Print progress
            status = "✅" if result['average_score'] >= 0.75 else "⚠️ "
            diff_icon = {"easy": "🟢", "ambiguous": "🟡", "multi_hop": "🔵", "adversarial": "🔴"}
            icon = diff_icon.get(result['difficulty'], "⬜")
            print(f"{status} {icon} Q{result['question_id']:02d} [{result['difficulty']:10s}]: "
                  f"faith={result['faithfulness']:.2f} rel={result['answer_relevancy']:.2f} "
                  f"prec={result['context_precision']:.2f} rec={result['context_recall']:.2f} "
                  f"avg={result['average_score']:.2f}")

        # Calculate aggregate metrics
        n = len(all_faithfulness)
        avg_faithfulness = sum(all_faithfulness) / n
        avg_relevancy = sum(all_relevancy) / n
        avg_precision = sum(all_precision) / n
        avg_recall = sum(all_recall) / n

        # Define targets (from Week 15 PRD + PDF rubric)
        metrics = {
            "faithfulness": MetricScore(
                metric_name="Faithfulness",
                score=round(avg_faithfulness, 3),
                target=0.90,
                floor=0.70,
                passed=avg_faithfulness >= 0.90,
                safe=avg_faithfulness >= 0.70
            ),
            "answer_relevancy": MetricScore(
                metric_name="Answer Relevancy",
                score=round(avg_relevancy, 3),
                target=0.80,
                floor=0.60,
                passed=avg_relevancy >= 0.80,
                safe=avg_relevancy >= 0.60
            ),
            "context_precision": MetricScore(
                metric_name="Context Precision",
                score=round(avg_precision, 3),
                target=0.70,
                floor=0.50,
                passed=avg_precision >= 0.70,
                safe=avg_precision >= 0.50
            ),
            "context_recall": MetricScore(
                metric_name="Context Recall",
                score=round(avg_recall, 3),
                target=0.80,
                floor=0.70,
                passed=avg_recall >= 0.80,
                safe=avg_recall >= 0.70
            ),
        }

        scorecard = EvaluationScorecard(
            timestamp=datetime.utcnow().isoformat(),
            experiment_name=experiment_name,
            total_questions=len(golden_set),
            metrics=metrics,
            details=results
        )

        return scorecard


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Evaluate golden set baseline"""

    parser = argparse.ArgumentParser(description="Run Ragas evaluation on golden set")
    parser.add_argument("--experiment", default="baseline", help="Experiment name for the scorecard")
    parser.add_argument("--use-copilot", action="store_true", help="Use live copilot for evaluation")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("📊 Ragas Evaluation — Golden Set")
    print("=" * 60)

    # Load golden set
    golden_set = load_golden_set_from_csv("eval/golden_set.csv")
    print(f"✅ Loaded {len(golden_set)} questions from eval/golden_set.csv")

    # Initialize copilot if requested
    copilot = None
    if args.use_copilot:
        print("\n🔧 Initializing CopilotSlice for live evaluation...")
        try:
            from copilot_app import CopilotSlice, SAMPLE_DOCS
            copilot = CopilotSlice()
            copilot.ingest_docs(SAMPLE_DOCS)
            print("✅ CopilotSlice ready")
        except Exception as e:
            print(f"⚠️  CopilotSlice failed: {e}")
            print("   Falling back to ideal-answer evaluation")
            copilot = None

    # Evaluate
    evaluator = RagasEvaluator(copilot_app=copilot)
    scorecard = evaluator.evaluate_golden_set(golden_set, experiment_name=args.experiment)

    # Print scorecard
    print("\n" + "=" * 60)
    print(f"📈 Scorecard: {args.experiment}")
    print("=" * 60)

    for metric_name, metric in scorecard.metrics.items():
        if metric.passed:
            status = "✅ PASS"
        elif metric.safe:
            status = "⚠️  CAUTION"
        else:
            status = "❌ FAIL"

        bar_fill = int(metric.score * 20)
        bar = "█" * bar_fill + "░" * (20 - bar_fill)

        print(f"\n{metric.metric_name}:")
        print(f"  Score:  {metric.score:.3f}  [{bar}]")
        print(f"  Target: {metric.target:.3f} | Floor: {metric.floor:.3f}")
        print(f"  Status: {status}")

    # Overall summary
    summary = scorecard.to_dict()["summary"]
    print("\n" + "=" * 60)
    if summary["all_passed"]:
        print("✅ ALL METRICS PASSED — Ready for production!")
    elif summary["all_safe"]:
        print("⚠️  ALL METRICS SAFE — Can proceed with caution")
    else:
        print("❌ SOME METRICS BELOW FLOOR — Needs improvement before shipping")
    print(f"   Overall quality score: {summary['overall_quality']:.3f}")
    print("=" * 60)

    # Save scorecard
    scorecard.to_json("scorecard.json")
    print("\n📁 Full results saved to: scorecard.json")

    # Find worst case (for LLM-integrated task)
    worst = min(scorecard.details, key=lambda x: x['faithfulness'])
    print(f"\n🔍 Worst case (lowest faithfulness):")
    print(f"   Q{worst['question_id']}: {worst['question']}")
    print(f"   Faithfulness: {worst['faithfulness']:.3f}")
    print(f"   Average score: {worst['average_score']:.3f}")


if __name__ == "__main__":
    main()
