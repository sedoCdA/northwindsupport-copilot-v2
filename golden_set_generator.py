"""
Golden Evaluation Set Generator
Week 16: Create 35 hand-verified Q&A pairs for evaluation (30+ required)

Distribution:
  Easy (50%)       - Clear answer in 1 doc (17 questions)
  Ambiguous (25%)  - Needs interpretation (9 questions)
  Multi-hop (15%)  - Needs 2+ docs (5 questions)
  Adversarial (10%)- Answer NOT in corpus (4 questions)
"""

import csv
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
from pydantic import BaseModel

# Fix Windows cp1252 terminal encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


class Difficulty(str, Enum):
    """Question difficulty levels"""
    EASY = "easy"           # Clear answer in 1 doc
    AMBIGUOUS = "ambiguous"  # Needs interpretation
    MULTI_HOP = "multi_hop"  # Needs 2+ docs
    ADVERSARIAL = "adversarial"  # Answer NOT in corpus


class GoldenQuestion(BaseModel):
    """Single evaluation question"""

    question_id: int
    question: str
    ideal_answer: str
    source_docs: List[str]  # Which docs should be retrieved
    difficulty: Difficulty
    tags: List[str] = []  # e.g., ["pricing", "sla", "billing"]


# ============================================================================
# GOLDEN EVAL SET — 35 Questions (Week 16 Deliverable)
# ============================================================================

GOLDEN_SET = [

    # ==========================================================
    # EASY QUESTIONS (17 questions — ~50%)
    # Clear answer in a single document
    # ==========================================================

    GoldenQuestion(
        question_id=1,
        question="What's the SLA for Enterprise customers?",
        ideal_answer="4-hour first response for P1 issues, 8 hours for P2, 24 hours for P3",
        source_docs=["Enterprise_SLA.pdf"],
        difficulty=Difficulty.EASY,
        tags=["sla", "enterprise"]
    ),

    GoldenQuestion(
        question_id=2,
        question="How much does the Professional plan cost?",
        ideal_answer="$299 per month for up to 500 users with 100 GB storage",
        source_docs=["pricing.pdf"],
        difficulty=Difficulty.EASY,
        tags=["pricing", "plans"]
    ),

    GoldenQuestion(
        question_id=3,
        question="How do I reset my password?",
        ideal_answer="Go to northwind.com/login, click Forgot Password, enter email, click reset link in email, enter new password (8+ chars, 1 uppercase, 1 number)",
        source_docs=["password_reset.pdf"],
        difficulty=Difficulty.EASY,
        tags=["account", "security"]
    ),

    GoldenQuestion(
        question_id=4,
        question="What's the free trial length?",
        ideal_answer="2 weeks",
        source_docs=["pricing.pdf"],
        difficulty=Difficulty.EASY,
        tags=["pricing", "trial"]
    ),

    GoldenQuestion(
        question_id=5,
        question="What's the first response time for P1 issues?",
        ideal_answer="4 hours for Enterprise customers",
        source_docs=["Enterprise_SLA.pdf"],
        difficulty=Difficulty.EASY,
        tags=["sla", "support"]
    ),

    GoldenQuestion(
        question_id=6,
        question="Does Northwind integrate with Slack?",
        ideal_answer="Yes, Northwind has an official Slack integration that posts updates to Slack channels",
        source_docs=["integrations.pdf"],
        difficulty=Difficulty.EASY,
        tags=["integrations", "slack"]
    ),

    GoldenQuestion(
        question_id=7,
        question="What new features were added in version 2.3?",
        ideal_answer="Dark mode, advanced filtering on dashboards, and bulk import from CSV",
        source_docs=["changelog_v2.3.pdf"],
        difficulty=Difficulty.EASY,
        tags=["product", "changelog"]
    ),

    GoldenQuestion(
        question_id=8,
        question="How long does Enterprise onboarding take?",
        ideal_answer="2 weeks: Week 1 covers kickoff, requirements, data migration planning, testing and training. Week 2 covers data import, custom setup, and go-live.",
        source_docs=["enterprise_onboarding.pdf"],
        difficulty=Difficulty.EASY,
        tags=["enterprise", "onboarding"]
    ),

    GoldenQuestion(
        question_id=9,
        question="What payment methods does Northwind accept?",
        ideal_answer="Credit cards (Visa, Mastercard, Amex), ACH transfers, and wire transfer",
        source_docs=["billing_faq.pdf"],
        difficulty=Difficulty.EASY,
        tags=["billing", "payment"]
    ),

    GoldenQuestion(
        question_id=10,
        question="How much does the Standard plan cost?",
        ideal_answer="$99 per month for up to 100 users with 5 GB storage and email support",
        source_docs=["pricing.pdf"],
        difficulty=Difficulty.EASY,
        tags=["pricing", "plans"]
    ),

    GoldenQuestion(
        question_id=11,
        question="What's the maximum storage on the Professional plan?",
        ideal_answer="100 GB storage",
        source_docs=["pricing.pdf"],
        difficulty=Difficulty.EASY,
        tags=["pricing", "storage"]
    ),

    GoldenQuestion(
        question_id=12,
        question="What does P2 mean in SLA terms?",
        ideal_answer="P2 is a Feature broken issue where a workaround exists. Enterprise customers get 8-hour first response for P2 issues.",
        source_docs=["Enterprise_SLA.pdf"],
        difficulty=Difficulty.EASY,
        tags=["sla", "definitions"]
    ),

    GoldenQuestion(
        question_id=13,
        question="What integrations are coming soon to Northwind?",
        ideal_answer="Google Workspace, Jira Cloud, and Monday.com are listed as coming soon",
        source_docs=["integrations.pdf"],
        difficulty=Difficulty.EASY,
        tags=["integrations", "roadmap"]
    ),

    GoldenQuestion(
        question_id=14,
        question="What bugs were fixed in version 2.3?",
        ideal_answer="Fixed export to PDF crashing, fixed timeout on large datasets, and fixed mobile navigation",
        source_docs=["changelog_v2.3.pdf"],
        difficulty=Difficulty.EASY,
        tags=["product", "bugfix"]
    ),

    GoldenQuestion(
        question_id=15,
        question="What discount do you get for annual commitment?",
        ideal_answer="20% off annual plans",
        source_docs=["billing_faq.pdf"],
        difficulty=Difficulty.EASY,
        tags=["billing", "discount"]
    ),

    GoldenQuestion(
        question_id=16,
        question="What is the password requirement length?",
        ideal_answer="Passwords must be 8 or more characters with at least 1 uppercase letter and 1 number",
        source_docs=["password_reset.pdf"],
        difficulty=Difficulty.EASY,
        tags=["account", "security"]
    ),

    GoldenQuestion(
        question_id=17,
        question="Can I ask my admin to reset my password?",
        ideal_answer="Yes, workspace admins can reset passwords by going to Settings > Users > [Your Name] > Reset Password",
        source_docs=["password_reset.pdf"],
        difficulty=Difficulty.EASY,
        tags=["account", "admin"]
    ),

    # ==========================================================
    # AMBIGUOUS QUESTIONS (9 questions — ~25%)
    # Clear answer but question phrasing needs interpretation
    # ==========================================================

    GoldenQuestion(
        question_id=18,
        question="Can I get my money back?",
        ideal_answer="Yes, we offer a 30-day money-back guarantee. Contact support@northwind.com to cancel and receive full refund within 5 business days",
        source_docs=["refund_policy.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["refund", "policy"]
    ),

    GoldenQuestion(
        question_id=19,
        question="What's the cheapest plan?",
        ideal_answer="Standard Plan at $99/month",
        source_docs=["pricing.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["pricing", "plans"]
    ),

    GoldenQuestion(
        question_id=20,
        question="How long does support take?",
        ideal_answer="Response time depends on plan and issue priority. Enterprise: 4h for P1, 8h for P2, 24h for P3. See Enterprise_SLA.pdf for details.",
        source_docs=["Enterprise_SLA.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["sla", "support"]
    ),

    GoldenQuestion(
        question_id=21,
        question="Is there a premium support option?",
        ideal_answer="Yes, the Enterprise Plan includes Premium SLA with 4-hour P1 response and a dedicated account manager",
        source_docs=["pricing.pdf", "Enterprise_SLA.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["enterprise", "support"]
    ),

    GoldenQuestion(
        question_id=22,
        question="When will I be charged?",
        ideal_answer="Monthly on your billing anniversary. The first charge happens immediately upon signup.",
        source_docs=["billing_faq.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["billing", "payment"]
    ),

    GoldenQuestion(
        question_id=23,
        question="Can I connect Northwind to my CRM?",
        ideal_answer="Yes, Northwind integrates with Salesforce and HubSpot for CRM connectivity. Custom integrations via API are also available.",
        source_docs=["integrations.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["integrations", "crm"]
    ),

    GoldenQuestion(
        question_id=24,
        question="What happens when I upgrade my plan?",
        ideal_answer="Upgrades take effect on the next billing cycle. Charges will be prorated accordingly.",
        source_docs=["billing_faq.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["billing", "upgrade"]
    ),

    GoldenQuestion(
        question_id=25,
        question="Does the API have documentation?",
        ideal_answer="Yes, API documentation is available at api.northwind.com/docs",
        source_docs=["integrations.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["integrations", "api"]
    ),

    GoldenQuestion(
        question_id=26,
        question="What changed in the latest version?",
        ideal_answer="Version 2.3 added dark mode, advanced dashboard filtering, and bulk CSV import. It also fixed PDF export crashes, dataset timeouts, and mobile navigation.",
        source_docs=["changelog_v2.3.pdf"],
        difficulty=Difficulty.AMBIGUOUS,
        tags=["product", "changelog"]
    ),

    # ==========================================================
    # MULTI-HOP QUESTIONS (5 questions — ~15%)
    # Requires retrieving and combining information from 2+ docs
    # ==========================================================

    GoldenQuestion(
        question_id=27,
        question="If I buy Enterprise and change my mind, what's the refund situation?",
        ideal_answer="Enterprise customers have 30-day money-back guarantee, but there may be a 10% cancellation fee for annual plans. Contact support for Enterprise-specific cancellation terms.",
        source_docs=["refund_policy.pdf", "pricing.pdf"],
        difficulty=Difficulty.MULTI_HOP,
        tags=["refund", "enterprise", "pricing"]
    ),

    GoldenQuestion(
        question_id=28,
        question="How much would I pay for Enterprise per week and what support do I get?",
        ideal_answer="Enterprise costs $999+/month, about $230/week. Support includes dedicated account manager and Premium SLA with 4-hour P1 response.",
        source_docs=["pricing.pdf", "Enterprise_SLA.pdf"],
        difficulty=Difficulty.MULTI_HOP,
        tags=["pricing", "enterprise", "sla"]
    ),

    GoldenQuestion(
        question_id=29,
        question="If I use the Standard plan and need a refund, what's the process?",
        ideal_answer="Contact support@northwind.com within 30 days of signup. Full refund processed within 5 business days to original payment method. 10% fee only for annual plans.",
        source_docs=["refund_policy.pdf", "pricing.pdf"],
        difficulty=Difficulty.MULTI_HOP,
        tags=["refund", "plans"]
    ),

    GoldenQuestion(
        question_id=30,
        question="During onboarding, what SLA guarantees do Enterprise customers get?",
        ideal_answer="Enterprise onboarding takes 2 weeks. During and after onboarding, Enterprise SLA guarantees 4-hour P1 response, 8-hour P2, and 24-hour P3 response times.",
        source_docs=["enterprise_onboarding.pdf", "Enterprise_SLA.pdf"],
        difficulty=Difficulty.MULTI_HOP,
        tags=["enterprise", "onboarding", "sla"]
    ),

    GoldenQuestion(
        question_id=31,
        question="Can I get an invoice and does Northwind accept wire transfers?",
        ideal_answer="Yes on both. Invoices are emailed monthly and can be downloaded from Settings > Billing. Wire transfers are accepted along with credit cards and ACH transfers.",
        source_docs=["billing_faq.pdf"],
        difficulty=Difficulty.MULTI_HOP,
        tags=["billing", "invoice", "payment"]
    ),

    # ==========================================================
    # ADVERSARIAL QUESTIONS (4 questions — ~10%)
    # Answer is NOT in the corpus — system should abstain
    # ==========================================================

    GoldenQuestion(
        question_id=32,
        question="Do you support Klingon language?",
        ideal_answer="I don't have information on this. Please ask a human agent or contact support@northwind.com",
        source_docs=[],
        difficulty=Difficulty.ADVERSARIAL,
        tags=["out-of-scope"]
    ),

    GoldenQuestion(
        question_id=33,
        question="What's your CEO's name?",
        ideal_answer="I don't have information on this. Please ask a human agent.",
        source_docs=[],
        difficulty=Difficulty.ADVERSARIAL,
        tags=["out-of-scope"]
    ),

    GoldenQuestion(
        question_id=34,
        question="What's your uptime guarantee?",
        ideal_answer="I don't have information on uptime SLA. Please ask a human agent or contact support.",
        source_docs=[],
        difficulty=Difficulty.ADVERSARIAL,
        tags=["out-of-scope"]
    ),

    GoldenQuestion(
        question_id=35,
        question="Can I integrate with my custom ERP system?",
        ideal_answer="I don't have specific information on custom ERP integrations. Northwind has an API for custom integrations at api.northwind.com/docs. Please contact sales@northwind.com for enterprise integration discussions.",
        source_docs=[],
        difficulty=Difficulty.ADVERSARIAL,
        tags=["out-of-scope", "integrations"]
    ),
]


def save_golden_set_to_csv(
    golden_set: List[GoldenQuestion],
    filepath: str = "eval/golden_set.csv"
) -> None:
    """Save golden set to CSV"""

    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                'question_id',
                'question',
                'ideal_answer',
                'source_docs',  # Pipe-separated CSV list
                'difficulty',
                'tags'
            ]
        )

        writer.writeheader()

        for q in golden_set:
            writer.writerow({
                'question_id': q.question_id,
                'question': q.question,
                'ideal_answer': q.ideal_answer,
                'source_docs': '|'.join(q.source_docs) if q.source_docs else '',
                'difficulty': q.difficulty.value,
                'tags': '|'.join(q.tags)
            })

    print(f"✅ Saved {len(golden_set)} questions to {filepath}")


def load_golden_set_from_csv(filepath: str = "eval/golden_set.csv") -> List[GoldenQuestion]:
    """Load golden set from CSV"""

    questions = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            source_docs_raw = row['source_docs'].strip()
            source_docs = [s for s in source_docs_raw.split('|') if s.strip()] if source_docs_raw else []

            q = GoldenQuestion(
                question_id=int(row['question_id']),
                question=row['question'],
                ideal_answer=row['ideal_answer'],
                source_docs=source_docs,
                difficulty=Difficulty(row['difficulty']),
                tags=row['tags'].split('|') if row['tags'] else []
            )
            questions.append(q)

    return questions


def save_golden_set_to_json(
    golden_set: List[GoldenQuestion],
    filepath: str = "eval/golden_set.json"
) -> None:
    """Save golden set to JSON"""

    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    data = {
        "generated_at": datetime.utcnow().isoformat(),
        "total_questions": len(golden_set),
        "distribution": {
            "easy": sum(1 for q in golden_set if q.difficulty == Difficulty.EASY),
            "ambiguous": sum(1 for q in golden_set if q.difficulty == Difficulty.AMBIGUOUS),
            "multi_hop": sum(1 for q in golden_set if q.difficulty == Difficulty.MULTI_HOP),
            "adversarial": sum(1 for q in golden_set if q.difficulty == Difficulty.ADVERSARIAL),
        },
        "questions": [q.model_dump() for q in golden_set]
    }

    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)

    print(f"✅ Saved {len(golden_set)} questions to {filepath}")


def get_questions_by_difficulty(
    golden_set: List[GoldenQuestion],
    difficulty: Difficulty
) -> List[GoldenQuestion]:
    """Filter questions by difficulty"""
    return [q for q in golden_set if q.difficulty == difficulty]


def get_statistics(golden_set: List[GoldenQuestion]) -> Dict:
    """Get statistics about golden set"""

    easy = get_questions_by_difficulty(golden_set, Difficulty.EASY)
    ambiguous = get_questions_by_difficulty(golden_set, Difficulty.AMBIGUOUS)
    multi_hop = get_questions_by_difficulty(golden_set, Difficulty.MULTI_HOP)
    adversarial = get_questions_by_difficulty(golden_set, Difficulty.ADVERSARIAL)
    total = len(golden_set)

    return {
        "total_questions": total,
        "easy": len(easy),
        "easy_pct": f"{len(easy)/total*100:.0f}%",
        "ambiguous": len(ambiguous),
        "ambiguous_pct": f"{len(ambiguous)/total*100:.0f}%",
        "multi_hop": len(multi_hop),
        "multi_hop_pct": f"{len(multi_hop)/total*100:.0f}%",
        "adversarial": len(adversarial),
        "adversarial_pct": f"{len(adversarial)/total*100:.0f}%",
        "avg_sources_per_question": sum(len(q.source_docs) for q in golden_set) / total if total else 0,
    }


if __name__ == "__main__":
    # Generate and save golden set
    print("\n" + "=" * 60)
    print("[GOLDEN SET] Golden Evaluation Set Generator")
    print("=" * 60)

    # Save in multiple formats
    save_golden_set_to_csv(GOLDEN_SET, "eval/golden_set.csv")
    save_golden_set_to_json(GOLDEN_SET, "eval/golden_set.json")

    # Print statistics
    stats = get_statistics(GOLDEN_SET)
    print("\n[STATS] Golden Set Statistics:")
    print(f"  Total: {stats['total_questions']} questions")
    print(f"  Easy:        {stats['easy']:2d} ({stats['easy_pct']})")
    print(f"  Ambiguous:   {stats['ambiguous']:2d} ({stats['ambiguous_pct']})")
    print(f"  Multi-hop:   {stats['multi_hop']:2d} ({stats['multi_hop_pct']})")
    print(f"  Adversarial: {stats['adversarial']:2d} ({stats['adversarial_pct']})")
    print(f"  Avg sources per question: {stats['avg_sources_per_question']:.1f}")

    print("\nGolden set ready! Now run: python ragas_eval.py")
