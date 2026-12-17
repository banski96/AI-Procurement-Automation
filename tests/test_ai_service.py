
import json
from decimal import Decimal

import pytest

import app.ai_service as ai_service


@pytest.fixture
def comparison_data():
    return {
        "suppliers": [
            {
                "supplier": "Supplier A",
                "total_amount": Decimal("30000"),
                "eligible_for_recommendation": True,
            },
            {
                "supplier": "Supplier B",
                "total_amount": Decimal("35000"),
                "eligible_for_recommendation": True,
            },
        ],
        "eligible_suppliers": ["Supplier A", "Supplier B"],
        "potential_savings": Decimal("5000"),
    }


def test_analyze_suppliers(comparison_data, monkeypatch):
    gemini_response = {
        "recommended_supplier": "Supplier A",
        "reasoning": "Supplier A offers the lowest quoted price.",
        "trade_offs": ["Supplier B costs AED 5,000 more."],
        "considerations": [],
    }

    monkeypatch.setattr(
        ai_service,
        "ask_gemini",
        lambda prompt: json.dumps(gemini_response),
    )

    result = ai_service.analyze_suppliers(comparison_data)

    assert result.recommended_supplier == "Supplier A"
    assert result.cost_savings == Decimal("5000")
    assert len(result.trade_offs) == 1


def test_reject_ineligible_recommendation(comparison_data, monkeypatch):
    gemini_response = {
        "recommended_supplier": "Supplier C",
        "reasoning": "Supplier C is the best choice.",
        "trade_offs": [],
        "considerations": [],
    }

    monkeypatch.setattr(
        ai_service,
        "ask_gemini",
        lambda prompt: json.dumps(gemini_response),
    )

    with pytest.raises(ValueError, match="not eligible"):
        ai_service.analyze_suppliers(comparison_data)


def test_invalid_gemini_json(comparison_data, monkeypatch):
    monkeypatch.setattr(
        ai_service,
        "ask_gemini",
        lambda prompt: "This is not JSON",
    )

    with pytest.raises(ValueError, match="invalid analysis JSON"):
        ai_service.analyze_suppliers(comparison_data)


def test_no_eligible_suppliers(comparison_data, monkeypatch):
    comparison_data["eligible_suppliers"] = []
    comparison_data["potential_savings"] = None

    def unexpected_gemini_call(prompt):
        raise AssertionError("Gemini should not be called.")

    monkeypatch.setattr(
        ai_service,
        "ask_gemini",
        unexpected_gemini_call,
    )

    result = ai_service.analyze_suppliers(comparison_data)

    assert result.recommended_supplier is None
    assert result.cost_savings is None
