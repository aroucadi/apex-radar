"""Unit tests for Granular Role Classifier."""

from src.pipeline.role_classifier import RoleClassifier, classify_role


def test_granular_role_specialization_classification():
    """Verify classification across AI, data architecture, security, and audit roles."""
    classifier = RoleClassifier()

    # GenAI / LLM
    res_genai = classifier.classify("Senior GenAI & LLM Solutions Engineer", "Deploying agentic RAG workflows.")
    assert res_genai.role_specialization == "genai_llm"
    assert res_genai.role_family == "AI & GenAI"

    # Data Architecture
    res_arch = classifier.classify("Enterprise Data Architect (Lakehouse)", "Designing Databricks unity catalog architecture.")
    assert res_arch.role_specialization == "data_architect"
    assert res_arch.role_family == "Data & Architecture"

    # SOX Internal Audit
    res_audit = classifier.classify("Interim Director of Internal Audit & SOX 404", "Leading ITGC control reviews and IFRS reporting.")
    assert res_audit.role_specialization == "sox_internal_audit"
    assert res_audit.role_family == "Audit, Risk & Compliance"

    # Cybersecurity
    res_sec = classifier.classify("Virtual CISO & Cloud Security Architect", "Zero-Trust architecture and SOC2 compliance.")
    assert res_sec.role_specialization == "cybersecurity_ciso"
    assert res_sec.role_family == "Security & Governance"

    # Delivery Lead
    res_del = classifier.classify("Technical Delivery Lead / Agile Coach", "Managing agile release train and cross-functional teams.")
    assert res_del.role_specialization == "delivery_lead"
    assert res_del.role_family == "Agile & Delivery Leadership"


def test_dynamic_role_learning_and_registration(tmp_path):
    """Verify autonomous runtime learning of new role specializations."""
    custom_rules = tmp_path / "custom_role_rules.json"
    classifier = RoleClassifier(rules_path=custom_rules)

    # Register new specialization
    classifier.register_role_pattern(
        role_id="quantum_computing_lead",
        family="Emerging Tech",
        pattern=r"\b(quantum\s*computing|qubit|qiskit)\b",
    )

    res = classifier.classify("Lead Quantum Computing Architect", "Working with Qiskit and quantum circuits.")
    assert res.role_specialization == "quantum_computing_lead"
    assert res.role_family == "Emerging Tech"


def test_classify_role_convenience_function():
    """Verify module-level classify_role helper function."""
    res = classify_role("Senior GenAI & LLM Solutions Engineer", "Deploying agentic RAG workflows.")
    assert res.role_specialization == "genai_llm"
    assert res.role_family == "AI & GenAI"
