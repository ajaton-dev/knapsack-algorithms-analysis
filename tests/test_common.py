from src.common import verify_01, verify_frac


def test_verify_01_accepts_valid_selection() -> None:
    assert verify_01([1, 2, 3], [6, 10, 12], 4, 18, [0, 2]) == (True, "ok")
    assert verify_01([1, 2], [6, 10], 0, 0, []) == (True, "ok")


def test_verify_01_rejects_overweight_selection() -> None:
    ok, message = verify_01([3, 2], [6, 10], 4, 16, [0, 1])

    assert not ok
    assert "capacity" in message


def test_verify_01_rejects_duplicate_index() -> None:
    ok, message = verify_01([1], [6], 2, 12, [0, 0])

    assert not ok
    assert "duplicated" in message


def test_verify_01_rejects_wrong_value_and_bad_index() -> None:
    assert not verify_01([1], [6], 1, 5, [0])[0]
    assert not verify_01([1], [6], 1, 6, [1])[0]


def test_verify_frac_accepts_valid_fractions() -> None:
    assert verify_frac([2, 4], [6, 8], 4, 10.0, {0: 1.0, 1: 0.5}) == (
        True,
        "ok",
    )
    assert verify_frac([2], [6], 0, 0.0, {}) == (True, "ok")


def test_verify_frac_rejects_overweight_result() -> None:
    ok, message = verify_frac([3, 2], [6, 10], 4, 16.0, {0: 1.0, 1: 1.0})

    assert not ok
    assert "capacity" in message


def test_verify_frac_rejects_fraction_above_one() -> None:
    ok, message = verify_frac([2], [6], 4, 12.0, {0: 2.0})

    assert not ok
    assert "(0, 1]" in message


def test_verify_frac_rejects_wrong_value_and_bad_index() -> None:
    assert not verify_frac([2], [6], 2, 5.0, {0: 1.0})[0]
    assert not verify_frac([2], [6], 2, 6.0, {1: 1.0})[0]
