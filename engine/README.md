# specdrift (engine)

The Python engine behind SpecDrift: API diff between two library releases, static symbol graph, risk ranking, sandboxed old/new execution, verdicts and verified repairs.

```bash
pip install -e ".[dev]"
specdrift scan --config ../eval/networkx/suite.toml --out report.json
```

See the [repository README](https://github.com/TheRealDeal53/specdrift#readme) for the full picture and measured results.
