# Ontoweaver low-code adapter for BioCypher, synthetic protein and pathway data
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![BioCypher](https://img.shields.io/badge/BioCypher-Adapter-0A7A5A.svg)
![OntoWeaver](https://img.shields.io/badge/OntoWeaver-Low--Code-orange.svg)
![Tests](https://img.shields.io/badge/Tests-pytest-6D4C41.svg)
[![CI](https://github.com/iulusoy/ontoweaver-adapter/actions/workflows/ci.yaml/badge.svg)](https://github.com/iulusoy/ontoweaver-adapter/actions/workflows/ci.yaml)
![Croissant Metadata](https://img.shields.io/badge/Croissant-Metadata-blue)

This repository contains the code for the [OntoWeaver](https://ontoweaver.readthedocs.io/en/latest/) adapter creation pathway for [BioCypher](https://biocypher.org/), to create a knowledge graph from tabular protein interaction and protein-pathway participation datasets. The following files and folders can be found in this repo:

- synthetic input datasets (`data/in/synthetic_protein_interactions.tsv`, `data/in/synthetic_reactome_protein_pathway.tsv`)
- OntoWeaver mappings (`config/protein_interactions_mapping.yaml`, `config/protein_pathway_mapping.yaml`)
- a BioCypher schema (`config/schema_config.yaml`)
- a BioCypher runtime config (`config/biocypher_config.yaml`)

The `data` folder is thus responsible for holding the input data (the dataset can also be pulled from the web on-the-fly, but for convenience we have included it here). The `config` folder contains all configuration files. Upon running [`OntoWeaver`](https://ontoweaver.readthedocs.io/en/latest/), the directories `biocypher-log` and `biocypher-out` are created that contain logging information and output files, respectively.

## Knowledge graph architecture

The KG that is built from the raw data using the given `OntoWeaver` mappings contains the following node and edge types, in accordance with the [`BIOLINK` ontology](https://bioportal.bioontology.org/ontologies/BIOLINK)

**Node types**:
- `protein` (base node)
- `pathway`

Protein node labels are inferred from the `source`, `target`, and `uniprot_id` columns. Pathway node labels are inferred from the `pathway_id` column.

**Edge types**:
- `protein protein interaction` (base edge)
- `activation`
- `binding`
- `inhibition`
- `phosphorylation`
- `ubiquitination`
- `protein participates in pathway`

Protein interaction edge-specific properties are derived from input columns such as `is_directed`, `is_stimulation`, and consensus flags. Protein-pathway participation edge properties are derived from pathway source columns such as `relationship_type` and `evidence_code`.

## Source Data

The expected TSV columns in the protein interaction source data are:
- `source`, `target`
- `source_genesymbol`, `target_genesymbol`
- `is_directed`, `is_stimulation`, `is_inhibition`
- `consensus_direction`, `consensus_stimulation`, `consensus_inhibition`
- `type`
- `ncbi_tax_id_source`, `entity_type_source`
- `ncbi_tax_id_target`, `entity_type_target`

The expected TSV columns in the protein-pathway source data are:
- `uniprot_id`, `gene_symbol`, `ncbi_tax_id`, `entity_type_source`
- `pathway_id`, `pathway_name`, `pathway_description`
- `relationship_type`, `evidence_code`, `source_database`, `is_synthetic`

The bundled TSVs are synthetic tutorial data and may contain intentional noise or inconsistencies. The adapter mappings define the data contract at the header and column-reference level; they do not clean the source data.

The protein interaction `type` column is matched (case-insensitive) to edge labels via regex in the mapping file. The final KG looks like this:
![SKG](graph.png)

## Installation

Create a Python environment and install the libraries from `requirements.txt` into your environment, ie.

```bash
conda create --name ontoweaver-adapter python=3.13
conda activate ontoweaver-adapter
pip install uv
uv pip install -r requirements.txt
```

This will give you access to the OntoWeaver CLI (`ontoweave`).

## Build the knowledge graph

First, you need to update the `import_call_bin_prefix:` in `config/biocypher_config.yaml` to point to your Neo4j instance and database (for instructions, follow [the tutorial](https://biocypher.org/BioCypher/learn/tutorials/tutorial_basics_neo4j_offline/tutorial_004_neo4j_offline/)).

To then build the KG, run the following from the repository root:

```bash
ontoweave \
  --register adapter_transformers.py \
  --prop-sep ';' \
  --biocypher-config config/biocypher_config.yaml \
  --biocypher-schema config/schema_config.yaml \
  data/in/synthetic_protein_interactions.tsv:config/protein_interactions_mapping.yaml \
  data/in/synthetic_reactome_protein_pathway.tsv:config/protein_pathway_mapping.yaml
```
After a successful run, BioCypher writes timestamped output directories under `biocypher-out/`, containing:

- node CSV header and part files (for example `Protein-header.csv`, `Protein-part000.csv`)
- edge CSV header and part files per relation type
- `neo4j-admin-import-call.sh` (generated import command script)

Runtime logs are written to `biocypher-log/`.

## Import the graph into Neo4j

Each generated output folder includes a ready-to-run script:

```bash
bash biocypher-out/<timestamp>/neo4j-admin-import-call.sh
```
Run this script while the Neo4j instance is stopped, to import the graph into your instance as specified in the `biocypher_config.yaml`.

## Configuration Notes

### BioCypher config (`config/biocypher_config.yaml`)

- points schema to `config/schema_config.yaml`
- sets delimiter and array delimiter for Neo4j CSV generation
- includes a configured `neo4j.import_call_bin_prefix` that each user has to set to their own Neo4j instance

### Schema config (`config/schema_config.yaml`)

- uses `input_label` fields to map OntoWeaver output labels to schema concepts
- defines base and inherited nodes/edges and sets edge properties

### Mapping configs

#### Protein interactions (`config/protein_interactions_mapping.yaml`)

- maps `source` to subject node (`protein_source`)
- maps `target` to object node (`protein_target`)
- dispatches edge type from `type` column via regex
- maps node and edge properties from remaining columns
- normalizes gene symbols while preserving raw gene symbol values
- adds metadata (`source`, `version`) to all entities

#### Protein-pathway participation (`config/protein_pathway_mapping.yaml`)

- maps `uniprot_id` to subject node (`protein_source`) with final type `protein`
- maps `pathway_id` to object node (`pathway`)
- creates `protein_participates_in_pathway` edges
- maps protein, pathway, and edge properties from remaining columns
- uses registered reconciliation transformers from `adapter_transformers.py` to recover known shifted-row fields while preserving raw source values
- adds metadata (`source`, `version`) to all entities

### Reconciliation transformers (`adapter_transformers.py`)

The adapter registers custom OntoWeaver transformers to express intentional noisy-data reconciliation rules in the mapping layer:

- `reconcile_gene_symbol` normalizes gene-symbol case and can preserve raw gene-symbol values.
- `reconcile_pathway_field` detects the known shifted protein-pathway row pattern and recovers the intended mapped graph values without editing the TSV.

The `--prop-sep ';'` option keeps reconciled conflicting property values visible in the exported graph.

## Adapter and dataset metadata
The adapter and dataset metadata is contained in the [`croissant`](croissant.jsonld) file.

## BioCypher MCP-Informed Documentation

This README structure follows BioCypher MCP guidance for adapter documentation:

- clear data contract and schema mapping (`input_label` alignment)
- explicit execution and output workflow
- resource and import operational notes
- maintenance-friendly troubleshooting section

## Troubleshooting

- Command not found: ensure `ontoweave` is installed and on `PATH`.
- No output produced: check `biocypher-log/` for parsing or mapping errors.
- Unexpected edge labels: verify `type` values against regex rules in `config/protein_interactions_mapping.yaml`.
- Neo4j import warnings: inspect `neo4j-admin-import-call.sh` and confirm local Neo4j binary path in `config/biocypher_config.yaml`.

## License

MIT (see `LICENSE`).
