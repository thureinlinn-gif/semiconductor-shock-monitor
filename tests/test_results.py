import pandas as pd

from semiconductor_shock_monitor.results import FILES, load_main_results, verdict


def test_verdict_names_only_types_below_the_pass_mark():
    table = pd.DataFrame({"news": ["A", "B", "C"], "holm_p": [0.04, 0.05, None]})  # invented
    assert verdict(table) == "Passed the final test: A."
    assert verdict(table.iloc[1:]) == "No type of news passed the final test."


def test_only_the_main_result_is_shown(tmp_path):
    invented = pd.DataFrame({
        "event_type": "export restriction", "average_car": [-0.01, 0.5, 0.5],
        "measured": ["eight stocks", "SOXX chip fund", "eight stocks"], "window": ["-1 to 1", "-1 to 1", "0 to 5"],
    })
    for name in FILES.values():
        invented.to_csv(tmp_path / name, index=False)
    assert load_main_results(tmp_path)["move"].tolist() == [-1.0, -1.0]
