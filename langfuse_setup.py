"""
Langfuse Observability Setup
Week 16: Trace every request, track latency, cost, quality

Langfuse provides:
- Automatic trace capture with @observe decorator
- Dashboard for monitoring
- Token & cost tracking
- Quality metrics integration
- Experiment management
"""

import os
from typing import Optional, Dict, Any
from datetime import datetime

# Langfuse imports (optional - graceful fallback if not installed)
try:
    from langfuse import Langfuse, observe
    LANGFUSE_AVAILABLE = True
except ImportError:
    try:
        from langfuse import Langfuse
        from langfuse.decorators import observe, langfuse_context
        LANGFUSE_AVAILABLE = True
    except ImportError:
        LANGFUSE_AVAILABLE = False
        print("Langfuse not installed. Install with: pip install langfuse")


# ============================================================================
# LANGFUSE CLIENT INITIALIZATION
# ============================================================================

class LangfuseObserver:
    """
    Wrapper for Langfuse observability
    Handles tracing, metrics, experiments
    """
    
    def __init__(
        self,
        public_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        enabled: bool = True
    ):
        """
        Initialize Langfuse client
        
        Args:
            public_key: Langfuse public key (from env if not provided)
            secret_key: Langfuse secret key (from env if not provided)
            enabled: Whether to enable tracing
        """
        
        self.enabled = enabled and LANGFUSE_AVAILABLE
        
        if not self.enabled:
            print("⚠️  Langfuse tracing disabled")
            return
        
        public_key = public_key or os.getenv("LANGFUSE_PUBLIC_KEY")
        secret_key = secret_key or os.getenv("LANGFUSE_SECRET_KEY")
        
        if not public_key or not secret_key:
            print("⚠️  Langfuse keys not found. Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY")
            self.enabled = False
            return
        
        self.client = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            # Can also specify: host="http://localhost:3000" for self-hosted
        )
        
        print("✅ Langfuse initialized (observability enabled)")
    
    def trace_request(
        self,
        trace_name: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        metadata: Dict[str, Any] = None
    ):
        """
        Log a single request trace
        
        Args:
            trace_name: Name of the operation (e.g., "copilot.query")
            input_data: Input to the operation
            output_data: Output from the operation
            metadata: Additional metadata
        """
        
        if not self.enabled:
            return
        
        trace = self.client.trace(
            name=trace_name,
            input=input_data,
            output=output_data,
            metadata=metadata or {}
        )
        
        return trace
    
    def start_experiment(
        self,
        experiment_name: str,
        description: str = ""
    ):
        """Start a new experiment run"""
        
        if not self.enabled:
            return None
        
        # Experiments allow comparing two runs side-by-side in Langfuse
        return {
            "name": experiment_name,
            "description": description,
            "started_at": datetime.utcnow().isoformat()
        }
    
    def log_metric(
        self,
        metric_name: str,
        value: float,
        trace_id: Optional[str] = None
    ):
        """Log a quality metric"""
        
        if not self.enabled:
            return
        
        # In Langfuse, metrics are typically attached to spans/traces
        print(f"📊 Metric: {metric_name}={value:.3f}")


# ============================================================================
# DECORATOR FOR AUTOMATIC TRACING
# ============================================================================

def langfuse_trace(name: str = None):
    """
    Decorator to automatically trace function calls with Langfuse
    
    Usage:
        @langfuse_trace("my_operation")
        def my_function(x, y):
            return x + y
    
    Note: Requires @observe from langfuse.decorators
    """
    
    def decorator(func):
        if LANGFUSE_AVAILABLE:
            # Use Langfuse's built-in decorator
            return observe(name or func.__name__)(func)
        else:
            # Graceful fallback: no tracing
            return func
    
    return decorator


# ============================================================================
# EXAMPLE USAGE IN COPILOT
# ============================================================================

EXAMPLE_INSTRUMENTATION = """
# In copilot_app.py, wrap main pipeline:

from langfuse_setup import LangfuseObserver, langfuse_trace

observer = LangfuseObserver()

@langfuse_trace("retrieval")
def retrieve(self, question: str):
    # This call is automatically traced with:
    # - Input: question
    # - Output: retrieved chunks, latency, etc.
    # - Tokens & cost tracked if OpenAI integration enabled
    return self.collection.query(...)

@langfuse_trace("llm_generation")
def generate_answer(self, question: str, context: str):
    # LLM call automatically traced
    return self.client.chat.completions.create(...)

@langfuse_trace("copilot_query")
def query(self, question: str):
    # Full pipeline traced, with retrieval & generation as children
    response = CopilotResponse(...)
    return response
"""


# ============================================================================
# LANGFUSE DASHBOARD SCREENSHOTS
# ============================================================================

DASHBOARD_INSTRUCTIONS = """
# How to View Langfuse Dashboard

1. Sign up at: https://langfuse.com
2. Create a project
3. Get API keys: Public Key + Secret Key
4. Set environment variables:
   export LANGFUSE_PUBLIC_KEY="pk_..."
   export LANGFUSE_SECRET_KEY="sk_..."

5. Run your copilot:
   python copilot_app.py

6. Open dashboard: https://cloud.langfuse.com
   - Traces tab: See all requests
   - Click a trace: See full call hierarchy (retrieval → LLM)
   - Metrics tab: See token usage, latency, cost

# Sample Trace View
{
  "trace_id": "abc123",
  "name": "copilot.query",
  "started_at": "2024-06-17T10:30:00Z",
  "ended_at": "2024-06-17T10:30:01.45Z",
  "input": {
    "question": "What's the SLA for Enterprise?"
  },
  "output": {
    "answer": "4-hour first response for P1...",
    "citations": ["Enterprise_SLA.pdf"],
    "confidence": 0.95
  },
  "children": [
    {
      "name": "retrieval",
      "duration_ms": 150,
      "tokens_in": 10,
      "tokens_out": 0
    },
    {
      "name": "llm_generation",
      "duration_ms": 1100,
      "tokens_in": 250,
      "tokens_out": 45,
      "cost_usd": 0.0075
    }
  ],
  "total_duration_ms": 1250,
  "total_cost_usd": 0.0076
}
"""


# ============================================================================
# EXPERIMENT RUNNER
# ============================================================================

class ExperimentRunner:
    """
    Run experiments and track results in Langfuse
    
    Usage:
        runner = ExperimentRunner()
        baseline = runner.run_experiment("baseline", copilot, golden_set)
        exp1 = runner.run_experiment("top_k_5", copilot_modified, golden_set)
        runner.compare(baseline, exp1)
    """
    
    def __init__(self, observer: Optional[LangfuseObserver] = None):
        self.observer = observer or LangfuseObserver()
        self.results = {}
    
    def run_experiment(
        self,
        exp_name: str,
        copilot_app,
        golden_set: list,
        description: str = ""
    ) -> Dict:
        """
        Run experiment: evaluate copilot on golden set
        
        Returns:
            {
                "exp_name": "baseline",
                "metrics": {...},
                "timestamp": "2024-06-17T10:30:00Z"
            }
        """
        
        print(f"\n🧪 Running experiment: {exp_name}")
        
        # Import here to avoid circular imports
        from ragas_eval import RagasEvaluator
        
        evaluator = RagasEvaluator(copilot_app)
        scorecard = evaluator.evaluate_golden_set(golden_set, experiment_name=exp_name)
        
        result = {
            "exp_name": exp_name,
            "description": description,
            "timestamp": scorecard.timestamp,
            "metrics": {
                k: {
                    "score": v.score,
                    "target": v.target,
                    "passed": v.passed
                }
                for k, v in scorecard.metrics.items()
            }
        }
        
        self.results[exp_name] = result
        
        return result
    
    def compare(self, baseline_name: str, exp_name: str):
        """
        Compare two experiments
        
        Returns:
            Delta for each metric (exp - baseline)
        """
        
        if baseline_name not in self.results or exp_name not in self.results:
            print("❌ Both experiments must be in results")
            return
        
        baseline = self.results[baseline_name]
        experiment = self.results[exp_name]
        
        print(f"\n📊 Comparing {baseline_name} vs {exp_name}:\n")
        
        deltas = {}
        
        for metric_name in baseline["metrics"]:
            baseline_score = baseline["metrics"][metric_name]["score"]
            exp_score = experiment["metrics"][metric_name]["score"]
            delta = exp_score - baseline_score
            delta_pct = (delta / baseline_score * 100) if baseline_score > 0 else 0
            
            deltas[metric_name] = {
                "baseline": baseline_score,
                "experiment": exp_score,
                "delta": delta,
                "delta_pct": delta_pct
            }
            
            direction = "📈" if delta > 0 else "📉" if delta < 0 else "➡️"
            print(f"{direction} {metric_name:20s}: {baseline_score:.3f} → {exp_score:.3f} ({delta:+.3f})")
        
        return deltas


# ============================================================================
# INITIALIZATION
# ============================================================================

def initialize_observability(
    public_key: Optional[str] = None,
    secret_key: Optional[str] = None
) -> LangfuseObserver:
    """
    Initialize global observability
    
    Usage in main app:
        from langfuse_setup import initialize_observability
        
        observer = initialize_observability()
        # Now @observe decorators will work automatically
    """
    
    return LangfuseObserver(
        public_key=public_key,
        secret_key=secret_key,
        enabled=True
    )


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔍 Langfuse Observability Setup")
    print("="*60)
    
    # Initialize
    observer = LangfuseObserver()
    
    print("\n✅ Langfuse configured and ready to trace requests")
    print("\nNext steps:")
    print("1. Run copilot_app.py with Langfuse initialized")
    print("2. View traces at: https://cloud.langfuse.com")
    print("3. Track metrics, tokens, latency, and cost")
