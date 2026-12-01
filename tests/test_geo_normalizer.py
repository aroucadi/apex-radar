"""Unit tests for Geographic Normalizer and District Suffix Stripper."""

from src.pipeline.geo_normalizer import GeoNormalizer, normalize_geo


def test_administrative_district_suffix_stripping():
    """Verify that German and DACH administrative suffixes are stripped cleanly."""
    normalizer = GeoNormalizer()

    # (Kreis) district
    res1 = normalizer.normalize("München (Kreis), Bayern, Germany")
    assert res1.city == "Munich"
    assert res1.country == "Germany"
    assert res1.region == "europe_uk"

    # am Main
    res2 = normalizer.normalize("Frankfurt am Main")
    assert res2.city == "Frankfurt"
    assert res2.country == "Germany"

    # im Breisgau
    res3 = normalizer.normalize("Freiburg im Breisgau, Germany")
    assert res3.city == "Freiburg"

    # -Umgebung / -Land (Austria)
    res4 = normalizer.normalize("Graz-Umgebung, Steiermark, Austria")
    assert res4.city == "Graz"
    assert res4.country == "Austria"

    # Region Hannover
    res5 = normalizer.normalize("Region Hannover")
    assert res5.city == "Hannover"

    # Bern-Mittelland (Switzerland)
    res6 = normalizer.normalize("Bern-Mittelland, Switzerland")
    assert res6.city == "Bern"
    assert res6.country == "Switzerland"
    assert res6.region == "switzerland"


def test_city_state_and_swiss_canton_canonicalization():
    """Verify city-state and multilingual Swiss canonicalization."""
    normalizer = GeoNormalizer()

    # Geneva in French and German
    assert normalizer.normalize("Genève, Suisse").city == "Geneva"
    assert normalizer.normalize("Genf, Schweiz").city == "Geneva"
    assert normalizer.normalize("Geneva, Switzerland").region == "switzerland"

    # Zurich with umlaut and folded
    assert normalizer.normalize("Zürich").city == "Zurich"
    assert normalizer.normalize("Zuerich, Switzerland").city == "Zurich"

    # Basel-Stadt
    assert normalizer.normalize("Basel-Stadt, CH").city == "Basel"

    # Vienna / Wien
    assert normalizer.normalize("Wien, Österreich").city == "Vienna"
    assert normalizer.normalize("Vienna, Austria").country == "Austria"


def test_multi_region_global_coverage():
    """Verify normalization across UK, GCC, and global tech corridors."""
    normalizer = GeoNormalizer()

    # London
    res_uk = normalizer.normalize("London, Greater London, United Kingdom")
    assert res_uk.city == "London"
    assert res_uk.country == "United Kingdom"
    assert res_uk.region == "europe_uk"

    # Dubai
    res_gcc = normalizer.normalize("DIFC, Dubai, UAE")
    assert res_gcc.city == "Dubai"
    assert res_gcc.country == "UAE"
    assert res_gcc.region == "gcc_mena"

    # Singapore
    res_sg = normalizer.normalize("Marina Bay, Singapore")
    assert res_sg.city == "Singapore"
    assert res_sg.country == "Singapore"
    assert res_sg.region == "global"

    # Remote detection
    res_remote = normalizer.normalize("100% Remote, Worldwide")
    assert res_remote.is_remote is True


def test_dynamic_geo_registry_registration(tmp_path):
    """Verify autonomous runtime registration of new geographic locations."""
    custom_path = tmp_path / "custom_geo.json"
    normalizer = GeoNormalizer(registry_path=custom_path)

    # Initially unknown town
    res_before = normalizer.normalize("Zug-Baar, Switzerland")
    assert res_before.city != "Zug"
    # Register dynamic alias
    normalizer.register_city_alias("zug-baar", "Zug", "Switzerland", "switzerland")

    res_after = normalizer.normalize("Zug-Baar, Switzerland")
    assert res_after.city == "Zug"
    assert res_after.country == "Switzerland"
    assert res_after.region == "switzerland"


def test_normalize_geo_convenience_function():
    """Verify module-level normalize_geo helper function."""
    res = normalize_geo("Geneva, Switzerland")
    assert res.city == "Geneva"
    assert res.country == "Switzerland"
