"""Reproducible simulation checks. Run from the repository root."""
from statistics import mean, median

from bearing_rul import fit, predict
from bearing_rul.data import demo


def evaluate(repeats=200):
    errors, selected, false_alarms = [], [], 0
    for seed in range(repeats):
        series = demo(seed)
        estimate = predict(series, 1.2)
        if estimate["stages"] == 2:
            selected.append(abs(estimate["change_time"] - 60))
        # Known generating law, current observation, no future observations.
        true_mean = (1.2 - series[-1][1]) / 0.015
        errors.append(abs(estimate["rul_mean"] - true_mean))
        false_alarms += fit(demo(seed, change=100)).change_time is not None
    return {
        "seeds_per_scenario": repeats,
        "two_stage_selected": len(selected),
        "median_abs_change_error_if_selected": median(selected) if selected else None,
        "one_stage_false_alarms": false_alarms,
        "mae_vs_conditional_mean": round(mean(errors), 6),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(evaluate(), indent=2))
