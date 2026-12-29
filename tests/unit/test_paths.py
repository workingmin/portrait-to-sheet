from portrait_to_sheet.core.paths import safe_slug


def test_safe_slug_normalizes_identifier() -> None:
    assert safe_slug(" Sample Person! 123 ") == "sample-person-123"
    assert safe_slug("") == "character"
