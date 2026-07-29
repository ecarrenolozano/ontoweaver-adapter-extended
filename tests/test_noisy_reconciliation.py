import pandas as pd


def load_adapter_transformers(repo_root):
    import importlib.util

    module_path = repo_root / "adapter_transformers.py"
    spec = importlib.util.spec_from_file_location("adapter_transformers", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_split_gene_symbol_taxonomy_recovers_known_taxonomy_suffix(repo_root):
    module = load_adapter_transformers(repo_root)
    assert module.split_gene_symbol_taxonomy("akt19606") == ("AKT1", "9606")


def test_split_gene_symbol_taxonomy_normalizes_symbol_without_taxonomy_suffix(repo_root):
    module = load_adapter_transformers(repo_root)
    assert module.split_gene_symbol_taxonomy("egfr") == ("EGFR", None)


def test_reconciled_pathway_field_repairs_shifted_pathway_row(repo_root):
    module = load_adapter_transformers(repo_root)
    row = pd.Series(
        {
            "uniprot_id": "P31749",
            "gene_symbol": "akt19606",
            "ncbi_tax_id": "protein",
            "entity_type_source": "R-HSA-000010",
            "pathway_id": "Synthetic mTOR nutrient sensing",
            "pathway_name": "PI3K-AKT-mTOR growth signaling",
            "pathway_description": "participates_in",
            "relationship_type": "SYNTHETIC",
            "evidence_code": "Reactome-like dummy",
            "source_database": "True",
            "is_synthetic": pd.NA,
        }
    )

    assert module.reconciled_pathway_field(row, "genesymbol") == "AKT1"
    assert module.reconciled_pathway_field(row, "raw_genesymbol") == "akt19606"
    assert module.reconciled_pathway_field(row, "ncbi_tax_id") == "9606"
    assert module.reconciled_pathway_field(row, "entity_type_source") == "protein"
    assert module.reconciled_pathway_field(row, "pathway_id") == "R-HSA-000010"
    assert module.reconciled_pathway_field(row, "pathway_name") == "Synthetic mTOR nutrient sensing"
    assert module.reconciled_pathway_field(row, "relationship_type") == "participates_in"
    assert module.reconciled_pathway_field(row, "evidence_code") == "SYNTHETIC"
    assert module.reconciled_pathway_field(row, "source_database") == "Reactome-like dummy"
    assert module.reconciled_pathway_field(row, "is_synthetic") == "True"
    assert (
        module.reconciled_pathway_field(row, "data_quality_note")
        == "recovered_from_shifted_pathway_row"
    )
