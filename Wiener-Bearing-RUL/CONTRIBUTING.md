# Contributing

For a bug, include the Python version, exact command, expected and actual behavior, and a small synthetic example. For numerical changes, include the relevant equation, units and a regression test that fails before the fix.

Run these checks from the root before opening a pull request.

```console
python -m unittest discover -s tests -v
python -m bearing_rul demo
python benchmark.py
```

Explain changes to the benchmark, including false positives and rejected cases. Do not commit third-party recordings, personal paths, tokens or unpublished machine data. Keep CI changes separate from numerical changes when possible. Please disclose any proposed dependency, network operation or new file-writing behavior.
