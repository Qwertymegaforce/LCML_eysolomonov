import pytest
from pipeline.validate import thresholds_passed_test, eval_thresholds_passed


test_cases = [
    ({'test': {'macro_f1': 0.7, 'accuracy': 0.7}}, True),
    ({'test': {'macro_f1': 0.4, 'accuracy': 0.7}}, False),
    ({'test': {'macro_f1': 0.7, 'accuracy': 0.4}}, False),
    ({'test': {'macro_f1': 0.4, 'accuracy': 0.4}}, False),
]


@pytest.mark.parametrize("payload, expected_outcome", test_cases)
def test_testtreshold(payload, expected_outcome):
    assert thresholds_passed_test(payload) == expected_outcome


eval_cases = [
    ({'eval': {'abv_acc': 0.8, 'inv_acc': 0.3}}, True),
    ({'eval': {'abv_acc': 0.7, 'inv_acc': 0.3}}, False),
    ({'eval': {'abv_acc': 0.8, 'inv_acc': 0.2}}, False),
    ({'eval': {'abv_acc': 0.7, 'inv_acc': 0.2}}, False),
]


@pytest.mark.parametrize("payload, expected_outcome", eval_cases)
def test_evaltreshold(payload, expected_outcome):
    assert eval_thresholds_passed(payload) == expected_outcome