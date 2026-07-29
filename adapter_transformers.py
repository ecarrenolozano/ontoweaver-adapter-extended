import re

import pandas as pd
from ontoweaver import base


KNOWN_TAXONOMY_IDS = ("9606", "10090", "10116")


def is_present(value):
    return value is not None and not pd.isna(value) and str(value) != ""


def shifted_pathway_row(row):
    return (
        str(row.get("ncbi_tax_id", "")) == "protein"
        and str(row.get("entity_type_source", "")).startswith("R-HSA-")
    )


def split_gene_symbol_taxonomy(value):
    text = str(value)
    for taxonomy_id in KNOWN_TAXONOMY_IDS:
        if text.endswith(taxonomy_id) and len(text) > len(taxonomy_id):
            return text[: -len(taxonomy_id)].upper(), taxonomy_id

    return text.upper(), None


def reconciled_pathway_field(row, field):
    if field == "raw_genesymbol":
        return row.get("gene_symbol")

    if field == "genesymbol":
        symbol, _ = split_gene_symbol_taxonomy(row.get("gene_symbol"))
        return symbol

    if not shifted_pathway_row(row):
        if field == "data_quality_note":
            return None
        return row.get(field)

    symbol, taxonomy_id = split_gene_symbol_taxonomy(row.get("gene_symbol"))
    shifted_values = {
        "genesymbol": symbol,
        "ncbi_tax_id": taxonomy_id,
        "entity_type_source": row.get("ncbi_tax_id"),
        "pathway_id": row.get("entity_type_source"),
        "pathway_name": row.get("pathway_id"),
        "pathway_description": row.get("pathway_name"),
        "relationship_type": row.get("pathway_description"),
        "evidence_code": row.get("relationship_type"),
        "source_database": row.get("evidence_code"),
        "is_synthetic": row.get("source_database"),
        "data_quality_note": "recovered_from_shifted_pathway_row",
    }
    return shifted_values.get(field, row.get(field))


class reconcile_gene_symbol(base.Transformer):
    def __call__(self, row, i):
        for column in self.columns:
            if column not in row:
                continue

            value = row[column]
            if not is_present(value):
                continue

            if getattr(self, "raw", False):
                result = str(value)
            else:
                result, _ = split_gene_symbol_taxonomy(value)

            yield self.create(result, row)


class reconcile_pathway_field(base.Transformer):
    def __call__(self, row, i):
        field = getattr(self, "repair_field", None)
        if not field:
            raise ValueError("reconcile_pathway_field requires a `repair_field` parameter.")

        result = reconciled_pathway_field(row, field)
        if not is_present(result):
            return

        yield self.create(str(result), row)
