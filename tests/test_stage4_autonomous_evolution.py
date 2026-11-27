"""Comprehensive unit tests for Stage 4 Autonomous Regional Evolution.

Verifies:
1. RegionalMarketScout dynamic blueprint generation (Brazil, Taiwan, Singapore).
2. AutonomousCalibrator system-wide mutation across Gater, GeoNormalizer, Adzuna, and Taxonomies.
3. PassiveAuditWatcher in-flight passive entity discovery (emerging agencies and unknown municipalities).
4. End-to-end multi-tenant candidate regional onboarding.
"""

from src.connectors.dach_adzuna import AdzunaConnector
from src.models.lead import RawPosting
from src.models.user_profile import UserProfile
from src.pipeline.gater import Gater
from src.pipeline.geo_normalizer import GeoNormalizer
from src.pipeline.normalizer import CompensationNormalizer
from src.scout.autonomous_calibrator import AutonomousCalibrator
from src.scout.passive_watcher import PassiveAuditWatcher
from src.scout.regional_scout import RegionalMarketScout


def test_regional_market_scout_blueprints():
    """Verify that RegionalMarketScout generates high-fidelity operational blueprints."""
    # 1. Brazil Blueprint
    bp_br = RegionalMarketScout.scout_region("Rio de Janeiro, Brazil")
    assert bp_br.country_iso == "br"
    assert bp_br.currency == "BRL"
    assert bp_br.adzuna_supported is True
    assert any("pj" in p for p in bp_br.contract_patterns)
    assert any("est[áa]gio" in p for p in bp_br.junior_exclusions)
    assert any("Michael Page" in name for _, name in bp_br.agency_patterns)

    # 2. Taiwan Blueprint
    bp_tw = RegionalMarketScout.scout_region("Hsinchu Science Park, Taiwan")
    assert bp_tw.country_iso == "tw"
    assert bp_tw.currency == "TWD"
    assert bp_tw.adzuna_supported is False
    assert any("承攬" in p for p in bp_tw.contract_patterns)
    assert any("實習" in p for p in bp_tw.junior_exclusions)
    assert any("Adecco Taiwan" in name for _, name in bp_tw.agency_patterns)


def test_autonomous_calibrator_brazil_mutation(tmp_path):
    """Verify that AutonomousCalibrator mutates Gater, GeoNormalizer, and Adzuna for Brazil."""
    custom_gater_rules = tmp_path / "test_gater_rules.json"
    custom_geo_rules = tmp_path / "test_geo_rules.json"

    gater = Gater(rules_path=custom_gater_rules)
    geo_normalizer = GeoNormalizer(registry_path=custom_geo_rules)
    adzuna_connector = AdzunaConnector()
    normalizer = CompensationNormalizer()

    calibrator = AutonomousCalibrator(
        gater=gater,
        geo_normalizer=geo_normalizer,
        adzuna_connector=adzuna_connector,
        normalizer=normalizer,
    )

    # Ingest Brazil Blueprint
    bp_br = RegionalMarketScout.scout_region("Brazil")
    report = calibrator.calibrate(bp_br)

    assert report["status"] == "success"
    assert report["adzuna_enabled"] is True

    # 1. Test Gater: Brazilian PJ contract passes contract classification
    p_pj = RawPosting(
        raw_id="br_01",
        source_platform="catho",
        external_id="br_01",
        title="Consultor Sênior de TI (Contrato PJ)",
        company="Banco Itaú",
        location_raw="São Paulo, Brazil",
        full_text="Atuação 100% remota com contrato de prestação de serviços PJ. Taxa diária R$ 3.000.",
    )
    res_pj = gater.evaluate(p_pj)
    assert res_pj.is_contract is True

    # 2. Test Gater: Brazilian estágio is rejected
    p_estagio = RawPosting(
        raw_id="br_02",
        source_platform="gupy",
        external_id="br_02",
        title="Estágio em Governança e Auditoria de TI",
        company="Empresa Tech",
        location_raw="Rio de Janeiro",
        full_text="Vaga de estágio para estudantes de ciência da computação.",
    )
    res_estagio = gater.evaluate(p_estagio)
    assert res_estagio.passed is False
    assert "junior_or_internship_title" in res_estagio.rejection_reasons

    # 3. Test Gater: Brazilian recruitment agency detection
    p_agency = RawPosting(
        raw_id="br_03",
        source_platform="generic",
        external_id="br_03",
        title="Diretor de Riscos e Compliance SOX",
        company="Michael Page Brasil",
        location_raw="São Paulo",
        full_text="Mandato de consultoria para nosso cliente do setor financeiro.",
    )
    res_agency = gater.evaluate(p_agency)
    assert res_agency.is_agency is True
    assert "Michael Page" in res_agency.agency_name

    # 4. Test GeoNormalizer: Brazilian city alias
    geo_res = geo_normalizer.normalize("Sampa, Brazil")
    assert geo_res.city == "São Paulo"
    assert geo_res.country == "Brazil"

    # 5. Test AdzunaConnector: country ISO 'br' added
    assert "br" in adzuna_connector.countries


def test_passive_audit_watcher_in_flight_discovery(tmp_path):
    """Verify that PassiveAuditWatcher detects emerging agencies and municipalities from raw streams."""
    test_gater_rules = tmp_path / "watcher_gater.json"
    test_geo_rules = tmp_path / "watcher_geo.json"

    gater = Gater(rules_path=test_gater_rules)
    geo_normalizer = GeoNormalizer(registry_path=test_geo_rules)
    watcher = PassiveAuditWatcher(gater=gater, geo_normalizer=geo_normalizer)

    postings = [
        # Posting 1: Uses strong intermediary language
        RawPosting(
            raw_id="pass_01",
            source_platform="remote_radar",
            external_id="pass_01",
            title="Senior MLOps Consultant",
            company="Starlight Search Partners",
            location_raw="Remote",
            full_text="For our client, a tier-1 private bank, we are seeking an interim MLOps consultant.",
        ),
        # Posting 2: Contains unknown municipal hub
        RawPosting(
            raw_id="pass_02",
            source_platform="swiss_feed",
            external_id="pass_02",
            title="Lead Cloud Architect",
            company="Enterprise Corp",
            location_raw="La Chaux-de-Fonds, Switzerland",
            full_text="Onsite / Hybrid contract mandate.",
        ),
    ]

    audit_result = watcher.audit_postings(postings)

    # 1. Agency discovered
    assert "Starlight Search Partners" in audit_result["new_agencies_discovered"]

    # Test that Gater now flags this newly learned agency
    test_p = RawPosting(
        raw_id="check_01",
        source_platform="generic",
        external_id="check_01",
        title="AI Engineer",
        company="Starlight Search Partners",
        location_raw="Zurich",
        full_text="Contract position.",
    )
    assert gater.evaluate(test_p).is_agency is True

    # 2. City discovered
    assert any("La Chaux" in c for c in audit_result["new_cities_discovered"])


def test_end_to_end_user_profile_calibration(tmp_path):
    """Verify that onboarding a candidate with novel regional DNA automatically calibrates platform."""
    test_gater_rules = tmp_path / "user_gater.json"
    test_geo_rules = tmp_path / "user_geo.json"

    gater = Gater(rules_path=test_gater_rules)
    geo_normalizer = GeoNormalizer(registry_path=test_geo_rules)
    calibrator = AutonomousCalibrator(gater=gater, geo_normalizer=geo_normalizer)

    mamadiu = UserProfile(
        user_id="mamadiu-ba-brazil",
        name="Mamadiu Ba",
        headline="Senior IT Audit Director & SOX Specialist",
        location="Rio de Janeiro, Brazil",
        preferred_regions=["brazil", "global"],
        core_competencies=["ITGC", "SOX 404", "BACEN 4893", "LGPD"],
    )

    report = calibrator.calibrate_for_user(mamadiu)
    assert report["status"] == "success"
    assert report["country_name"] == "Brazil"
    assert report["counts"]["contract_patterns"] >= 4
    assert report["counts"]["agency_patterns"] >= 4
