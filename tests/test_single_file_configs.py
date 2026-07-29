def test_config_files_parse_as_yaml(config_dir, load_yaml):
    config_paths = [
        config_dir / "biocypher_config.yaml",
        config_dir / "schema_config.yaml",
        config_dir / "protein_interactions_mapping.yaml",
        config_dir / "protein_pathway_mapping.yaml",
    ]

    for config_path in config_paths:
        data = load_yaml(config_path)
        assert data is not None, f"{config_path.name} parsed to no data"
        assert isinstance(data, dict), f"{config_path.name} did not parse to a mapping"


def test_biocypher_config_has_required_sections(config_dir, load_yaml):
    config = load_yaml(config_dir / "biocypher_config.yaml")

    assert "biocypher" in config
    assert "neo4j" in config
    assert config["biocypher"]["schema_config_path"] == "config/schema_config.yaml"


def test_biocypher_config_matches_documented_shape(config_dir, load_yaml):
    config = load_yaml(config_dir / "biocypher_config.yaml")
    biocypher_section = config["biocypher"]
    neo4j_section = config["neo4j"]

    assert isinstance(biocypher_section["offline"], bool)
    assert isinstance(biocypher_section["debug"], bool)
    assert biocypher_section["cache_directory"] == ".cache"
    assert biocypher_section["head_ontology"]["root_node"] == "entity"
    assert neo4j_section["delimiter"] == "\\t"
    assert neo4j_section["array_delimiter"] == "|"


def test_schema_config_has_expected_core_entries(config_dir, load_yaml):
    schema = load_yaml(config_dir / "schema_config.yaml")

    assert "protein" in schema
    assert "pathway" in schema
    assert "protein protein interaction" in schema
    assert "protein participates in pathway" in schema
    assert schema["protein"]["represented_as"] == "node"
    assert schema["pathway"]["represented_as"] == "node"
    assert schema["protein protein interaction"]["represented_as"] == "edge"
    assert schema["protein participates in pathway"]["represented_as"] == "edge"


def test_schema_entries_have_required_fields(config_dir, load_yaml):
    schema = load_yaml(config_dir / "schema_config.yaml")

    for entry_name, entry in schema.items():
        assert "represented_as" in entry, f"{entry_name} is missing represented_as"
        assert entry["represented_as"] in {"node", "edge"}
        assert "input_label" in entry, f"{entry_name} is missing input_label"


def test_mapping_configs_have_expected_top_level_sections(config_dir, load_yaml):
    mapping_paths = [
        config_dir / "protein_interactions_mapping.yaml",
        config_dir / "protein_pathway_mapping.yaml",
    ]

    for mapping_path in mapping_paths:
        mapping = load_yaml(mapping_path)
        assert "row" in mapping
        assert "transformers" in mapping
        assert "metadata" in mapping
        assert isinstance(mapping["transformers"], list)
        assert isinstance(mapping["metadata"], list)


def test_mapping_metadata_has_expected_entries(config_dir, load_yaml):
    mapping_paths = [
        config_dir / "protein_interactions_mapping.yaml",
        config_dir / "protein_pathway_mapping.yaml",
    ]

    for mapping_path in mapping_paths:
        mapping = load_yaml(mapping_path)
        metadata_keys = {key for item in mapping["metadata"] for key in item}
        assert {"source", "version"}.issubset(metadata_keys)
