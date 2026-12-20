"""Sample customer support policy scenarios for the Grounded Answer Checker."""

EXAMPLES = [
    {
        "name": "Fully Supported Return Policy",
        "reference": (
            "Customers may return unused items within 30 days of delivery for a full refund. "
            "Return shipping is free for defective products. "
            "Refunds are processed to the original payment method within 5 business days."
        ),
        "answer": (
            "Customers may return unused items within 30 days of delivery for a full refund. "
            "Refunds are processed to the original payment method within 5 business days."
        ),
        "expected_verdict": "SUPPORTED",
    },
    {
        "name": "Unsupported Shipping Policy",
        "reference": (
            "Standard shipping takes 5 business days within the United States. "
            "International shipping is not available for oversized items. "
            "Express shipping costs $20."
        ),
        "answer": (
            "International shipping is available for oversized items. "
            "Express shipping is completely free for all loyalty members."
        ),
        "expected_verdict": "UNSUPPORTED",
    },
    {
        "name": "Partially Supported Account Support Policy",
        "reference": (
            "Standard accounts include email support during business hours. "
            "Priority phone support is reserved for enterprise plans."
        ),
        "answer": (
            "Standard accounts include email support during business hours. "
            "Standard accounts also include 24/7 live chat support with a dedicated manager."
        ),
        "expected_verdict": "PARTIALLY_SUPPORTED",
    },
]