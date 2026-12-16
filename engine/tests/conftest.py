from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SUITE = REPO / "suites" / "tabula.toml"
FIXTURES = REPO / "fixtures"


@pytest.fixture(scope="session")
def cache_dir(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("specdrift-cache")


@pytest.fixture(scope="session")
def pipeline(cache_dir):
    if shutil.which("python3.12") is None:
        pytest.skip("python3.12 is required to build the fixture environments")
    from specdrift.config import SuiteConfig
    from specdrift.pipeline import Pipeline

    cfg = SuiteConfig.load(SUITE, {"suite": {"cache_dir": str(cache_dir)}})
    return Pipeline(cfg)


@pytest.fixture(scope="session")
def report(pipeline):
    return pipeline.scan(run_id="test-run")
