# Langfuse Observability — Northwind Support Copilot

## Setup

The copilot is instrumented with Langfuse `@observe` decorators on all 3 pipeline stages.

### Enable Tracing

1. Sign up at [langfuse.com](https://langfuse.com) (free tier available)
2. Create a project → copy Public Key and Secret Key
3. Add to `.env`:
   ```
   LANGFUSE_PUBLIC_KEY=pk_lf_...
   LANGFUSE_SECRET_KEY=sk_lf_...
   ```
4. Run the copilot: `python copilot_app.py`
5. View traces at [cloud.langfuse.com](https://cloud.langfuse.com)

### Without Credentials

The code gracefully degrades — if no Langfuse keys are set, a local warning is printed but the copilot still works. No functionality is lost.

---

## Instrumented Functions

| Function | Trace Name | What It Captures |
|----------|-----------|-----------------|
| `CopilotSlice.retrieve()` | `retrieve` | Input question, returned docs, similarity scores, latency |
| `CopilotSlice.generate_answer()` | `generate_answer` | Input (question + context), output answer, tokens used, latency |
| `CopilotSlice.query()` | `copilot_query` | Full pipeline: parent span with child retrieve + generate |

---

## Sample Trace Structure

When Langfuse is enabled, each query generates a trace like:

```json
{
  "trace_id": "trace_abc123",
  "name": "copilot_query",
  "started_at": "2026-06-18T10:30:00Z",
  "ended_at": "2026-06-18T10:30:01.45Z",
  "total_duration_ms": 1450,
  "input": {
    "question": "What is the SLA for Enterprise customers?"
  },
  "output": {
    "answer": "Enterprise customers get 4-hour first response for P1, 8h for P2, 24h for P3. [Enterprise_SLA.pdf]",
    "citations": ["Enterprise_SLA.pdf"],
    "confidence": "high",
    "confidence_score": 0.9
  },
  "children": [
    {
      "name": "retrieve",
      "started_at": "2026-06-18T10:30:00Z",
      "duration_ms": 142,
      "input": {"question": "What is the SLA for Enterprise customers?"},
      "output": {
        "sources": ["Enterprise_SLA.pdf", "pricing.pdf", "enterprise_onboarding.pdf"],
        "scores": [0.892, 0.721, 0.634]
      }
    },
    {
      "name": "generate_answer",
      "started_at": "2026-06-18T10:30:00.142Z",
      "duration_ms": 1308,
      "input": {
        "question": "What is the SLA for Enterprise customers?",
        "context_docs": 3
      },
      "output": {
        "answer_length": 147,
        "citations": ["Enterprise_SLA.pdf"],
        "model": "llama-3.1-8b-instant",
        "temperature": 0.2
      },
      "usage": {
        "input_tokens": 312,
        "output_tokens": 48,
        "total_tokens": 360
      }
    }
  ]
}
```

---

## Dashboard Metrics Available

Once traces are sent to Langfuse, the dashboard shows:

| Dashboard View | What You See |
|---------------|--------------|
| **Traces** | List of all queries with latency and status |
| **Trace Detail** | Full call hierarchy (retrieve → generate) |
| **Token Usage** | Input/output tokens per request |
| **Latency** | p50, p95, p99 latency percentiles |
| **Cost** | Per-query cost (when using paid APIs) |
| **Scores** | Custom metric annotations (faithfulness, etc.) |

---

## How to Add Langfuse Screenshots

After running the copilot with Langfuse keys set:

1. Open [cloud.langfuse.com](https://cloud.langfuse.com)
2. Go to **Traces** tab → screenshot the list view
3. Click one trace → screenshot the detail view showing retrieve + generate spans
4. Save screenshots as:
   - `observability/langfuse_traces_list.png`
   - `observability/langfuse_trace_detail.png`
5. Add to README_WEEK16.md:
   ```markdown
   ## Langfuse Observability
   
   ![Trace List](observability/langfuse_traces_list.png)
   ![Trace Detail](observability/langfuse_trace_detail.png)
   ```

---

## Current Status

| Component | Status |
|-----------|--------|
| `@observe` decorators added | ✅ Done |
| Graceful fallback (no keys) | ✅ Done |
| Langfuse package installed | ✅ Done (`langfuse>=2.0.0`) |
| Cloud keys configured | ⚙️ Add to `.env` |
| Screenshots taken | ⚙️ Run with keys to generate |

---

*Langfuse docs: https://langfuse.com/docs*
