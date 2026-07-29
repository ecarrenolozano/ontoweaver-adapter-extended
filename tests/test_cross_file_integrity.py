def labels(value):
    if isinstance(value, list):
        return value

    return [value]


def transformer_config(transformer):
    return next(iter(transformer.values()))


def assert_mapping_references_only_schema_labels(mapping, valid_schema_labels):
    row_map = mapping["row"]["map"]
    assert row_map["to_subject"] in valid_schema_labels
    assert row_map["final_type"] in valid_schema_labels

    for transformer in mapping["transformers"]:
        transformer_map = transformer_config(transformer)

        if "to_object" in transformer_map:
            assert transformer_map["to_object"] in valid_schema_labels

        if "for_subject" in transformer_map:
            for subject_label in labels(transformer_map["for_subject"]):
                assert subject_label in valid_schema_labels

        if "for_object" in transformer_map:
            for object_label in labels(transformer_map["for_object"]):
                assert object_label in valid_schema_labels

        if "match" in transformer_map:
            for match_rule in transformer_map["match"]:
                for match_target in match_rule.values():
                    assert match_target["to_object"] in valid_schema_labels
                    assert match_target["final_type"] in valid_schema_labels
                    assert match_target["via_relation"] in valid_schema_labels


def referenced_columns(mapping):
    columns = {mapping["row"]["map"]["column"]}

    for transformer in mapping["transformers"]:
        transformer_map = transformer_config(transformer)
        columns.add(transformer_map["column"])

        if "match_type_from_column" in transformer_map:
            columns.add(transformer_map["match_type_from_column"])

    return columns


def test_mapping_references_only_schema_labels(config_dir, load_yaml, schema_labels):
    schema = load_yaml(config_dir / "schema_config.yaml")
    mappings = [
        load_yaml(config_dir / "protein_interactions_mapping.yaml"),
        load_yaml(config_dir / "protein_pathway_mapping.yaml"),
    ]
    valid_schema_labels = schema_labels(schema)

    for mapping in mappings:
        assert_mapping_references_only_schema_labels(mapping, valid_schema_labels)


def test_mapping_columns_exist_in_sample_data(config_dir, load_yaml, sample_columns):
    mapping = load_yaml(config_dir / "protein_interactions_mapping.yaml")
    sample_columns_set = set(sample_columns)

    assert referenced_columns(mapping).issubset(sample_columns_set)


def test_pathway_mapping_columns_exist_in_sample_data(
    config_dir,
    load_yaml,
    pathway_sample_columns,
):
    mapping = load_yaml(config_dir / "protein_pathway_mapping.yaml")
    sample_columns_set = set(pathway_sample_columns)

    assert referenced_columns(mapping).issubset(sample_columns_set)


def test_schema_properties_cover_edge_properties_from_mapping(config_dir, load_yaml):
    schema = load_yaml(config_dir / "schema_config.yaml")
    mappings = [
        load_yaml(config_dir / "protein_interactions_mapping.yaml"),
        load_yaml(config_dir / "protein_pathway_mapping.yaml"),
    ]

    edge_properties = {
        entry["input_label"]: set(entry.get("properties", []))
        for entry in schema.values()
        if entry.get("represented_as") == "edge"
    }
    mapped_edge_properties = {edge_label: set() for edge_label in edge_properties}

    for mapping in mappings:
        for transformer in mapping["transformers"]:
            transformer_map = transformer_config(transformer)

            if "to_property" not in transformer_map or "for_object" not in transformer_map:
                continue

            for object_label in labels(transformer_map["for_object"]):
                if object_label in mapped_edge_properties:
                    mapped_edge_properties[object_label].add(transformer_map["to_property"])

    assert mapped_edge_properties["protein_protein_interaction"] == edge_properties[
        "protein_protein_interaction"
    ]
    assert mapped_edge_properties["protein_participates_in_pathway"] == edge_properties[
        "protein_participates_in_pathway"
    ]
