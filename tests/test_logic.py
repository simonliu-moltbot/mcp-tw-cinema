import logic


def test_fetch_cinemas_has_content() -> None:
    data = logic.fetch_cinemas(force_refresh=True)
    assert isinstance(data, list)
    assert len(data) > 0, "Cinema dataset should not be empty."


def test_top_cinemas_limit() -> None:
    top = logic.top_cinemas(limit=3)
    assert len(top) <= 3
    assert all("screens" in entry for entry in top)


def test_find_cinema_by_partial_name() -> None:
    sample = logic.fetch_cinemas()
    assert sample, "Need at least one cinema."
    name_fragment = sample[0]["name"].split()[0]
    found = logic.find_cinema_by_name(name_fragment)
    assert found is not None
    assert name_fragment.lower() in found["name"].lower()
