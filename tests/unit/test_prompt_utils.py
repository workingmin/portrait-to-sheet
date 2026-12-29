from portrait_to_sheet.prompts.turnaround_prompt import parse_model_json


def test_parse_model_json_strips_markdown() -> None:
    payload = '```json\n{"subject": {"hair": "brown"}, "positive_prompt": "brown hair"}\n```'
    result = parse_model_json(payload)
    assert result["subject"]["hair"] == "brown"
    assert result["positive_prompt"] == "brown hair"


def test_parse_model_json_extracts_object() -> None:
    payload = 'prefix {"clothing": {"top": "black shirt"}} suffix'
    result = parse_model_json(payload)
    assert result["clothing"]["top"] == "black shirt"
