"""Pytest suite for the Grounded Answer Checker."""

from checker import check_answer, extract_claims, preprocess_text, verify_claim
from examples import EXAMPLES


def test_preprocess_text_normalizes_case_punctuation_and_whitespace() -> None:
    raw = "  Customers can't return   opened items!!  Fee is $19.99. "
    assert preprocess_text(raw) == "customers ca not return opened items fee is 19.99"


def test_extract_claims_handles_multiple_and_empty_sentences() -> None:
    text = "First claim.   \n\nSecond claim!  \n   "
    assert extract_claims(text) == ["First claim.", "Second claim!"]
    assert extract_claims("   \n  ") == []


def test_supported_claim() -> None:
    reference = "Orders can be canceled within 24 hours of placement."
    claim = "Orders can be canceled within 24 hours of placement."
    result = verify_claim(claim, reference)
    assert result["verdict"] == "SUPPORTED"
    assert result["explanation"]


def test_unsupported_claim_negation_conflict() -> None:
    reference = "International shipping is not available for oversized items."
    claim = "International shipping is available for oversized items."
    result = verify_claim(claim, reference)
    assert result["verdict"] == "UNSUPPORTED"
    assert "Negation mismatch" in result["explanation"]


def test_unsupported_claim_numeric_mismatch() -> None:
    reference = "Customers may return unused items within 30 days of delivery."
    claim = "Customers may return unused items within 60 days of delivery."
    result = verify_claim(claim, reference)
    assert result["verdict"] == "UNSUPPORTED"
    assert "60" in result["explanation"]


def test_partially_supported_claim() -> None:
    reference = "Warranty covers manufacturing defects for 12 months."
    claim = "Warranty covers manufacturing defects for 12 months worldwide including accidental drops."
    result = verify_claim(claim, reference)
    assert result["verdict"] == "PARTIALLY_SUPPORTED"
    assert "Partial match" in result["explanation"]


def test_empty_inputs() -> None:
    empty_answer = check_answer("Some reference policy.", "   ")
    assert empty_answer["overall_verdict"] == "UNSUPPORTED"
    assert empty_answer["total_claims"] == 0
    assert empty_answer["supported_claims"] == 0
    assert empty_answer["unsupported_claims"] == 0
    assert empty_answer["partial_claims"] == 0

    empty_ref = check_answer("", "Refunds are issued in 5 days.")
    assert empty_ref["overall_verdict"] == "UNSUPPORTED"
    assert empty_ref["total_claims"] == 1
    assert empty_ref["unsupported_claims"] == 1


def test_multiple_claims_mixed_verdicts() -> None:
    reference = (
        "Standard support runs Monday through Friday. "
        "Password resets expire after 15 minutes."
    )
    answer = (
        "Standard support runs Monday through Friday. "
        "Password resets expire after 60 minutes."
    )
    report = check_answer(reference, answer)
    assert report["overall_verdict"] == "PARTIALLY_SUPPORTED"
    assert report["total_claims"] == 2
    assert report["supported_claims"] == 1
    assert report["unsupported_claims"] == 1
    assert report["partial_claims"] == 0
    assert report["claims"][0]["verdict"] == "SUPPORTED"
    assert report["claims"][1]["verdict"] == "UNSUPPORTED"


def test_example_scenarios_match_expected_verdicts() -> None:
    assert len(EXAMPLES) == 3
    for example in EXAMPLES:
        report = check_answer(example["reference"], example["answer"])
        assert report["overall_verdict"] == example["expected_verdict"], (
            f"Failed scenario: {example['name']}"
        )