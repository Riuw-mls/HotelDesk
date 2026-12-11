"""Practice 7 — retest after debugging: fixed functions behave correctly, buggy logic is detected."""

import importlib.util
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit
D = Path(__file__).resolve().parents[2] / "debugging"


def load(folder: str, name: str):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", D / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def test_fixed_logical_error_total_price() -> None:
    assert load("fixed", "e3_logical_error").total_price("25000", date(2027, 3, 10), date(2027, 3, 12)) == Decimal(
        "50000"
    )


def test_buggy_logical_error_is_detected_by_test() -> None:
    """The unit test is what reveals the logical defect: the buggy code returns 75000."""
    assert load("buggy", "e3_logical_error").total_price("25000", date(2027, 3, 10), date(2027, 3, 12)) != Decimal(
        "50000"
    )


def test_fixed_runtime_error_no_reviews() -> None:
    assert load("fixed", "e2_runtime_error").average_rating([]) == 0.0


def test_fixed_type_error() -> None:
    assert load("fixed", "e4_type_error").apply_discount(Decimal("25000"), 10) == Decimal("22500")


def test_fixed_name_error() -> None:
    assert load("fixed", "e5_name_error").booking_reference(42) == "QH-000042"
