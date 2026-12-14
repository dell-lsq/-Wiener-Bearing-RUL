# Wiener-Bearing-RUL

A Python baseline for bearing researchers comparing one drift with a single change in drift. Start with a time-stamped health indicator (HI) that increases toward a fixed threshold. The program estimates the change time, reports the fitted parameters and calculates first-passage time quantiles. It preserves irregular sampling gaps.

[中文入门与 MATLAB 数据接口](README.zh-CN.md) · [Model and assumptions](docs/model.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

![Synthetic trajectory, fitted change point and first passage quantiles](examples/demo.svg)

## Run locally

From the directory containing this README, use Python 3.10+ with the standard library. No installation, API key or internet connection is required for local use.

```console
python -m bearing_rul demo
python -m bearing_rul predict examples/synthetic.csv --threshold 1.2 --until 100
python -m unittest discover -s tests -v
python benchmark.py
```

The example contains **synthetic** measurements. The time unit is arbitrary. At time 100, the selected model changes drift at time 60. Mean remaining time is 23.58 units. The central 90% interval is [22.22, 24.99], conditional on the fitted parameters. Absolute predicted mean crossing time is 123.58.

## Use your own indicator

Provide one UTF-8 CSV per bearing. Use exactly two columns named `time,hi`, in increasing time order. Keep the original timestamps when observations are missing. Remove incomplete observations before export. The default minimum is eight increments on each side, so at least 17 observations are required. Use `--min-steps` to change it.

```console
python -m bearing_rul predict my_hi.csv --threshold 3.5 --until 80
```

The threshold and cutoff above only illustrate syntax. Choose a physically defensible threshold independently of the held-out future. The cutoff is inclusive. The program parses the file, then fits and checks crossings only on the retained prefix. RUL units match the time column. A prior observed crossing or a nonpositive final drift prevents a new finite-mean forecast.

### Optional XJTU-SY input

Obtain the data from the [dataset authors](https://github.com/WangBiaoXJTU/xjtu-sy-bearing-datasets). Point the extractor at one directory of snapshots, such as `Bearing1_1`. Use a new output filename. Shell redirection can replace an existing file. In Windows PowerShell 5.1, use the command in the Chinese guide to preserve UTF-8.

```sh
python -m bearing_rul extract data/Bearing1_1 --channel horizontal --interval 1 > rms.csv
```

The first and second columns represent horizontal and vertical vibration. Each numbered CSV requires a two-column header and 32,768 data rows. RMS uses the selected channel without centering. File 1 is time zero. If consecutive files are one minute apart, use interval 1 for minutes. Missing file numbers preserve elapsed time. Verify the sensor, file format and interval before use. RMS can be noisy or nonmonotonic. Check model suitability before forecasting.

The reader has been tested with generated fixtures. No real bearing recordings are bundled or used in the results below. When using XJTU-SY, cite Wang, Lei, Li & Li (2020), [A Hybrid Prognostics Approach for Estimating Remaining Useful Life of Rolling Element Bearings](https://doi.org/10.1109/TR.2018.2882682).

## Reproduce the simulation check

Run `python benchmark.py`. Each scenario uses seeds 0–199, diffusion 0.003 and four omitted observations. The two-stage drift rises from 0.002 to 0.015 after time 60. The control keeps drift 0.002 through time 100. The simulation deliberately has a strong drift contrast.

| Check | Local result |
|---|---:|
| Two-stage paths classified as two-stage | 200 / 200 |
| Median absolute change-time error among detections | 0 time units |
| Single-stage paths incorrectly split | 3 / 200 |
| Mean absolute error against the known conditional mean, two-stage scenario | 0.677141 time units |

The last metric compares the estimated mean against the analytical conditional mean for each simulated path. It does not measure error against observed failures. Results do not establish performance on industrial data, variable loads or low-speed bearings.

## Scope and next experiments

This is an offline research baseline. It assumes the latest drift persists, uses shared diffusion across stages and omits parameter uncertainty. It cannot anticipate a future unobserved change. Avoid using its output alone for equipment shutdown, inspection or safety decisions.

A useful next experiment is a held-out-bearing evaluation. Fix the HI definition, threshold and evaluation times on training bearings. Compare against a single-drift model at identical cutoffs, include rejected forecasts and report both MAE and interval coverage. See [the evaluation plan](docs/evaluation.md).

License: [MIT](LICENSE) for the project code. External datasets remain subject to their own terms.
