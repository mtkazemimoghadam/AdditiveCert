# Contributing

Use Python 3.10 or newer. From the repository root, run
`python -m unittest discover -s tests -v`. For a bug report, include a
minimal JSON example, command, Python version and expected and actual
results. For a new mathematical routine, document assumptions and complexity
and add a small test with an independent reference computation.

## Test the distribution

These commands use a fresh temporary virtual environment on Linux or macOS.
Run from the repository root. By default `build` creates the source archive
and builds the wheel from that archive.

```sh
repo="$PWD"
tmp=$(mktemp -d)
python -m venv "$tmp/venv"
. "$tmp/venv/bin/activate"
python -m pip install build twine
python -m build --outdir "$tmp/dist"
python -m twine check --strict "$tmp"/dist/*
python -m pip install --no-deps "$tmp"/dist/*.whl
python -m pip check
(
  cd "$tmp" || exit 1
  python -I -m unittest discover -s "$repo/tests" -v
  additivecert analyze "$repo/examples/sample.json" --method walsh -o record.json
  cmp record.json "$repo/examples/sample_certificate.json"
  additivecert verify record.json --method sparse
)
deactivate
```

Keep credentials, proprietary data and private research drafts out of commits
and issues. Contributions are under the [MIT license](LICENSE). Support
correctness and performance claims with reproducible evidence.
