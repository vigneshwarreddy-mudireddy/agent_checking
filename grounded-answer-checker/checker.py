"""Deterministic, lightweight claim checker for AI-generated answers.

This is a transparent baseline, not a semantic entailment model. It uses
normalized content-word overlap and conservative checks for numbers and
negation. See README.md for known limitations.
"""

from __future__ import annotations

import argparse
import re
from typing import Any

# Common words that add little value when comparing short policy claims.
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from",
    "in", "is", "it", "must", "of", "on", "or", "the", "their", "they",
    "this", "to", "will", "with", "within", "you",
}

# Small, explicit normalization map for common wording variations.
SYNONYMS = {
    "annually": "year",
    "annual": "year",
    "yearly": "year",
    "unused": "unused",
    "products": "product",
    "customers": "customer",
    "employees": "employee",
    "days": "day",
    "requests": "request",
    "submitted": "submit",
    "receives": "receive",
    "received": "receive",
    "receiving": "receive",
}

NEGATION_WORDS = {"not", "no", "never", "cannot", "can't", "without", "ineligible"}


def extract_claims(answer: str) -> list[str]:
    """Split an answer into non-empty sentence-like claims."""
    if not isinstance(answer, str):
        raise TypeError("answer must be a string")
    # Split at sentence-ending punctuation, while retaining simple abbreviations
    # as a known limitation of this lightweight approach.
    parts = re.split(r"(?<=[.!?])\s+|\n+", answer.strip())
    return [part.strip(" \t\r\n-•") for part in parts if part.strip(" \t\r\n-•")]


def preprocess_text(text: str) -> str:
    """Lowercase text, normalize a few common forms, and collapse whitespace."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    text = text.lower().replace("’", "'")
    text = re.sub(r"can't", "cannot", text)
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _tokens(text: str) -> list[str]:
    normalized = preprocess_text(text)
    result = []
    for token in normalized.split():
        token = SYNONYMS.get(token, token)
        if token not in STOP_WORDS:
            result.append(token)
    return result


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def _has_negation(text: str) -> bool:
    return any(token in NEGATION_WORDS for token in preprocess_text(text).split())


def verify_claim(claim: str, reference: str) -> dict[str, str]:
    """Return a verdict and explanation for one claim.

    SUPPORTED means all meaningful claim tokens appear in the reference.
    PARTIALLY_SUPPORTED means some, but not all, meaningful tokens appear.
    UNSUPPORTED means no meaningful overlap, or an obvious number/negation
    mismatch is detected. This is lexical evidence, not true semantic proof.
    """
    if not isinstance(claim, str) or not isinstance(reference, str):
        raise TypeError("claim and reference must be strings")

    claim_tokens = _tokens(claim)
    reference_tokens = set(_tokens(reference))

    if not claim.strip():
        return {"verdict": "UNSUPPORTED", "explanation": "The claim is empty."}
    if not reference.strip():
        return {"verdict": "UNSUPPORTED", "explanation": "The reference document is empty."}
    if not claim_tokens:
        return {
            "verdict": "UNSUPPORTED",
            "explanation": "The claim contains no meaningful words to verify.",
        }

    claim_numbers = _numbers(claim)
    reference_numbers = _numbers(reference)
    if claim_numbers and reference_numbers and not claim_numbers.issubset(reference_numbers):
        return {
            "verdict": "UNSUPPORTED",
            "explanation": (
                f"The claim includes number(s) {', '.join(sorted(claim_numbers))}, "
                "which are not present in the reference."
            ),
        }

    claim_negated = _has_negation(claim)
    reference_negated = _has_negation(reference)
    if claim_negated != reference_negated and (
        claim_negated or reference_negated
    ):
        return {
            "verdict": "UNSUPPORTED",
            "explanation": "The claim and reference differ in negation; this may indicate a contradiction.",
        }

    matched = [token for token in claim_tokens if token in reference_tokens]
    missing = [token for token in claim_tokens if token not in reference_tokens]
    coverage = len(matched) / len(claim_tokens)

    if not missing:
        return {
            "verdict": "SUPPORTED",
            "explanation": "All meaningful claim terms were found in the reference.",
        }
    if matched:
        return {
            "verdict": "PARTIALLY_SUPPORTED",
            "explanation": (
                f"Some claim terms appear in the reference, but these term(s) "
                f"were not found: {', '.join(missing)}. Lexical overlap alone "
                "does not establish that the claim is true."
            ),
        }
    return {
        "verdict": "UNSUPPORTED",
        "explanation": "No meaningful claim terms were found in the reference.",
    }


def check_answer(reference: str, answer: str) -> dict[str, Any]:
    """Check each extracted claim and return an overall summary."""
    if not isinstance(reference, str) or not isinstance(answer, str):
        raise TypeError("reference and answer must be strings")

    claims = extract_claims(answer)
    results = []
    for claim in claims:
        check = verify_claim(claim, reference)
        results.append({
            "claim": claim,
            "verdict": check["verdict"],
            "explanation": check["explanation"],
        })

    counts = {
        "supported": sum(item["verdict"] == "SUPPORTED" for item in results),
        "partially_supported": sum(item["verdict"] == "PARTIALLY_SUPPORTED" for item in results),
        "unsupported": sum(item["verdict"] == "UNSUPPORTED" for item in results),
    }

    if not results or counts["unsupported"] == len(results):
        overall = "UNSUPPORTED"
    elif counts["supported"] == len(results):
        overall = "SUPPORTED"
    else:
        overall = "PARTIALLY_SUPPORTED"

    return {
        "overall_verdict": overall,
        "total_claims": len(results),
        **counts,
        "results": results,
    }


def _read_multiline(prompt: str) -> str:
    print(prompt)
    print("(Enter a blank line to finish.)")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if not line.strip():
            break
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check whether claims in an AI answer are grounded in a reference text."
    )
    parser.add_argument("--reference", help="Reference text (use quotes around the text).")
    parser.add_argument("--answer", help="AI-generated answer (use quotes around the text).")
    args = parser.parse_args()

    reference = args.reference if args.reference is not None else _read_multiline("Enter reference document:")
    answer = args.answer if args.answer is not None else _read_multiline("Enter AI-generated answer:")

    report = check_answer(reference, answer)
    print(f"\nOverall verdict: {report['overall_verdict']}")
    print(
        f"Claims: {report['total_claims']} | "
        f"Supported: {report['supported']} | "
        f"Partial: {report['partially_supported']} | "
        f"Unsupported: {report['unsupported']}"
    )
    for index, item in enumerate(report["results"], start=1):
        print(f"\n{index}. [{item['verdict']}] {item['claim']}")
        print(f"   {item['explanation']}")


if __name__ == "__main__":
    main()
