from savings.domain import (
    FindCouponsInput,
    FindCouponsOutput,
    ReportResultInput,
    ReportResultOutput,
)


def test_input_schema_forbids_additional_properties() -> None:
    schema = FindCouponsInput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["properties"]["merchants"]["maxItems"] == 5


def test_output_schema_forbids_additional_properties() -> None:
    schema = FindCouponsOutput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert "notice" in schema["required"]


def test_report_input_schema_forbids_additional_properties_and_uses_outcome_enum() -> None:
    schema = ReportResultInput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["properties"]["outcome"]["enum"] == ["worked", "failed"]
    assert schema["required"] == ["merchant", "code", "outcome"]


def test_report_output_schema_forbids_additional_properties() -> None:
    schema = ReportResultOutput.model_json_schema()
    assert schema["additionalProperties"] is False
    assert "notice" in schema["required"]
    assert "recorded" in schema["required"]
