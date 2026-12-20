import pytest

from aifootprint.scenario import Profile, _interp, annual


ROWS = [{"tokens": 100, "kwh": [1.0, 2.0]}, {"tokens": 200, "kwh": [2.0, 4.0]}]


def test_interpolation_between_points():
    assert _interp(ROWS, 150, "kwh") == pytest.approx([1.5, 3.0])


def test_interpolation_scales_linearly_outside_grid():
    assert _interp(ROWS, 50, "kwh") == pytest.approx([0.5, 1.0])
    assert _interp(ROWS, 400, "kwh") == pytest.approx([4.0, 8.0])


def test_annual_ranges_are_ordered_and_scale_with_users():
    base = Profile("x", users=10, responses_per_user_day=10, tokens_per_response=500,
                   model_mix={"openai/gpt-5.4": 1.0})
    double = Profile("y", users=20, responses_per_user_day=10, tokens_per_response=500,
                     model_mix={"openai/gpt-5.4": 1.0})
    a, b = annual(base), annual(double)
    assert a["tco2e"][0] <= a["tco2e"][1]
    assert b["mwh"][0] == pytest.approx(2 * a["mwh"][0])


def test_cleaner_grid_cuts_carbon_not_energy():
    p_ie = Profile("ie", 10, 10, 500, model_mix={"openai/gpt-5.4": 1.0}, zone="IRL")
    p_se = Profile("se", 10, 10, 500, model_mix={"openai/gpt-5.4": 1.0}, zone="SWE")
    ie, se = annual(p_ie), annual(p_se)
    assert ie["mwh"] == pytest.approx(se["mwh"])
    assert se["tco2e"][1] < ie["tco2e"][0]
