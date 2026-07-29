from pathlib import Path

import pytest
import yaml


@pytest.fixture(scope="session")
def repo_root():
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def config_dir(repo_root):
    return repo_root / "config"


@pytest.fixture(scope="session")
def data_file(repo_root):
    return repo_root / "data" / "in" / "synthetic_protein_interactions.tsv"


@pytest.fixture(scope="session")
def pathway_data_file(repo_root):
    return repo_root / "data" / "in" / "synthetic_reactome_protein_pathway.tsv"


@pytest.fixture(scope="session")
def load_yaml():
    def _load(path: Path):
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle)

    return _load


@pytest.fixture(scope="session")
def sample_columns(data_file):
    with data_file.open("r", encoding="utf-8") as handle:
        return handle.readline().strip().split("\t")


@pytest.fixture(scope="session")
def pathway_sample_columns(pathway_data_file):
    with pathway_data_file.open("r", encoding="utf-8") as handle:
        return handle.readline().strip().split("\t")


@pytest.fixture(scope="session")
def schema_labels():
    def _get(schema):
        return {entry["input_label"] for entry in schema.values() if "input_label" in entry}

    return _get
