"""
Quick test script to verify copilot_app.py works without interactive mode.
Runs 5 demo questions and exits.
"""
import sys
import os

# Fix Windows encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Patch input to avoid interactive loop
import builtins
_input_call_count = [0]
def mock_input(prompt=''):
    _input_call_count[0] += 1
    if _input_call_count[0] > 1:
        return 'quit'
    return 'What is the refund policy for annual plans?'

builtins.input = mock_input

# Now run copilot_app main
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from copilot_app import CopilotSlice, SAMPLE_DOCS

print("\n" + "="*60)
print("NORTHWIND SUPPORT COPILOT - Week 16 Vertical Slice TEST")
print("="*60)

print("\n[INIT] Initializing CopilotSlice...")
copilot = CopilotSlice()

print("\n[INGEST] Ingesting docs...")
copilot.ingest_docs(SAMPLE_DOCS)

# Test 5 questions
test_questions = [
    "What's the SLA response time for P1 issues for Enterprise customers?",
    "How much does the Professional plan cost per month?",
    "Can I get a refund if I cancel after 15 days?",
    "How do I reset my password?",
    "Does Northwind integrate with Slack?",
]

print("\n[DEMO] Running test questions...")
print("="*60)

for i, question in enumerate(test_questions, 1):
    print(f"\nQ{i}: {question}")
    response = copilot.query(question)
    answer_short = response.answer[:200] + "..." if len(response.answer) > 200 else response.answer
    print(f"A{i}: {answer_short}")
    print(f"   Citations: {response.citations}")
    print(f"   Confidence: {response.confidence.value} | Latency: {response.total_latency_ms:.0f}ms")
    print("-"*60)

print("\n[OK] All test questions completed successfully!")
print("[OK] copilot_app.py runs end-to-end without errors")
print("[OK] Week 16 Vertical Slice: PASS")
