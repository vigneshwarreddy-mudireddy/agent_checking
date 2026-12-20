## Author

Developed by Vigneshwar Reddy Mudireddy
## Project Objective

This project was developed to explore the challenges
of AI hallucinations and understand how generated
responses can be evaluated against trusted source
documents.

# Grounded Answer Checker

A lightweight, deterministic Python CLI tool that checks whether individual claims in an AI-generated answer are supported by a given reference document.

## Problem Statement

AI-generated responses often mix accurate statements with fabricated details, wrong numbers, or inverted rules. Manual fact-checking is slow, while sending every answer to another paid LLM adds cost, latency, and unpredictability. This project provides a transparent, zero-cost baseline for claim-level grounding checks.

## Features

- Splits answers into individual sentences/claims (`extract_claims`).
- Normalizes text case, punctuation, common contractions, and whitespace (`preprocess_text`).
- Evaluates each claim against the single best-matching reference sentence (`verify_claim`).
- Flags negation mismatches (e.g., *available* vs. *not available*) and unsupported numbers (e.g., *60 days* vs. *30 days*).
- Aggregates claim-level verdicts and counts into an overall verdict (`check_answer`).
- Provides a simple CLI and realistic customer support examples.

## Architecture and Workflow

1. **Claim Extraction (`extract_claims`)**: Splits the answer into non-empty sentence-level claims.
2. **Preprocessing (`preprocess_text`)**: Lowercases text, expands negative contractions, strips unnecessary punctuation while preserving decimals, and normalizes whitespace.
3. **Claim Verification (`verify_claim`)**:
   - Finds the single reference sentence with the highest content-token coverage.
   - Checks for explicit negation polarity conflicts.
   - Checks that all numbers in the claim appear in that reference sentence.
   - Classifies the claim as `SUPPORTED` (≥ 75% match), `PARTIALLY_SUPPORTED` (40%–74% match), or `UNSUPPORTED` (< 40% match, negation conflict, or numeric mismatch).
4. **Result Aggregation (`check_answer`)**: Counts total, supported, partial, and unsupported claims and computes the overall verdict.

## Design Decision: Deterministic Rules vs. Paid LLM APIs

Deterministic checks were chosen instead of paid LLM APIs because they require **no API keys or external billing**, run **offline in milliseconds**, produce **100% reproducible outputs**, and provide **transparent, auditable explanations** for why every claim passed or failed.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Here is one of any example on the input :
```Enter reference document:
(Enter a blank line to finish.)
Customers may return unused items within 30 days of delivery for a full refund.
Refunds are processed to the original payment method within 5 business days.

Enter AI-generated answer:
(Enter a blank line to finish.)
Customers may return unused items within 30 days of delivery for a full refund.
Express shipping is free for all orders.
```
## And outcome:
```
Overall verdict: PARTIALLY_SUPPORTED
Claims: 2 | Supported: 1 | Partial: 0 | Unsupported: 1

1. [SUPPORTED] Customers may return unused items within 30 days of delivery for a full refund.
   All meaningful claim terms were found in the reference.

2. [UNSUPPORTED] Express shipping is free for all orders.
   No meaningful claim terms were found in the reference.
   ```
