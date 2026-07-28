from case_study_mcp.server import create_equal_weighted_return_index


def test_return_index_tool_calls_saved_index_builder(monkeypatch):
    expected = {"status": "created", "name": "china_rare_earths_equal_weighted"}

    def fake_builder(name, tickers, start, end, interval, refresh):
        assert name == "china_rare_earths_equal_weighted"
        assert tickers == ["MP", "USAR"]
        assert (start, end, interval, refresh) == ("2025-01-01", "2025-02-01", "1d", False)
        return expected

    monkeypatch.setattr("case_study_mcp.server.create_saved_equal_weighted_return_index", fake_builder)

    result = create_equal_weighted_return_index(
        "china_rare_earths_equal_weighted",
        ["MP", "USAR"],
        "2025-01-01",
        "2025-02-01",
    )

    assert result == expected
