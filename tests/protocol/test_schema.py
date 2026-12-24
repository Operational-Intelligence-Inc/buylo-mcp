from savings.domain import FindCouponsInput, FindCouponsOutput


def test_input_schema_forbids_additional_properties() -> None:
    schema = FindCouponsInput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["properties"]["merchants"]["maxItems"] == 5


def test_output_schema_forbids_additional_properties() -> None:
    schema = FindCouponsOutput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert "notice" in schema["required"]
