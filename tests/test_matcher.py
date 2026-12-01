"""Tests for Span-Blanking Regex Matcher and Skills Taxonomy."""

from src.pipeline.matcher import SpanBlankingMatcher
from src.pipeline.skills_taxonomy import SkillsTaxonomyRegistry


def test_span_blanking_prevents_substring_collisions():
    """Verify that longest-match-first span blanking prevents shorter tokens from matching inside longer entities."""
    matcher = SpanBlankingMatcher()

    # 1. PostgreSQL should match 'postgres' and NEVER 'sql'
    res_pg = matcher.extract("We are hiring a Lead PostgreSQL Database Administrator.")
    assert "postgres" in res_pg
    assert "sql" not in res_pg

    # 2. JavaScript should match 'javascript' and NEVER 'java'
    res_js = matcher.extract("Fullstack developer needed with strong JavaScript and Node.js skills.")
    assert "javascript" in res_js
    assert "java" not in res_js

    # 3. LoRA fine-tuning vs LoRaWAN
    res_lora = matcher.extract("Fine-tuning open weights with LoRA and QLoRA for domain adaptation.")
    assert "lora_finetuning" in res_lora

    res_lorawan = matcher.extract("Embedded firmware engineer for LoRaWAN gateway communication.")
    assert "lora_finetuning" not in res_lorawan


def test_standalone_skills_match_correctly():
    """Verify that standalone tokens match when not inside composite entities."""
    matcher = SpanBlankingMatcher()

    text = "Senior Software Engineer proficient in SQL, Java, Python, and Docker."
    skills = matcher.extract(text)

    assert "sql" in skills
    assert "java" in skills
    assert "python" in skills
    assert "docker" in skills


def test_single_letter_r_context_guardrail():
    """Verify that single-letter 'R' language matches only in valid data science / statistical context."""
    matcher = SpanBlankingMatcher()

    # Valid data science context
    valid_text = "Statistical modeling and predictive analytics using R and Python."
    assert "r_lang" in matcher.extract(valid_text)

    # Invalid non-programming context
    invalid_text = "Toys R Us retail store customer support representative."
    assert "r_lang" not in matcher.extract(invalid_text)


def test_match_competencies_dynamic_span_blanking():
    """Verify that candidate profile competencies match with span-blanking, preventing false collisions."""
    matcher = SpanBlankingMatcher()

    candidate_competencies = [
        "PostgreSQL",
        "SQL",
        "JavaScript",
        "Java",
        "Cloud Security",
        "C",
    ]

    # Mandate with composite technologies
    mandate_1 = "Looking for an expert in PostgreSQL, JavaScript, and Cloud Security."
    matched_1 = matcher.match_competencies(candidate_competencies, mandate_1)

    assert "PostgreSQL" in matched_1
    assert "JavaScript" in matched_1
    assert "Cloud Security" in matched_1
    # Crucial: SQL, Java, and C should NOT be matched
    assert "SQL" not in matched_1
    assert "Java" not in matched_1
    assert "C" not in matched_1

    # Mandate with standalone baseline skills
    mandate_2 = "Backend engineer with strong SQL and Java required."
    matched_2 = matcher.match_competencies(candidate_competencies, mandate_2)

    assert "SQL" in matched_2
    assert "Java" in matched_2
    assert "PostgreSQL" not in matched_2
    assert "JavaScript" not in matched_2


def test_dynamic_autonomous_skill_learning(tmp_path):
    """Verify that new skills can be learned autonomously at runtime and persisted."""
    custom_registry_path = tmp_path / "custom_skills_registry.json"
    registry = SkillsTaxonomyRegistry(registry_path=custom_registry_path)
    matcher = SpanBlankingMatcher(registry=registry)

    # Initially, 'vllm' does not exist
    text = "High throughput model inference using vLLM and TensorRT-LLM."
    assert "vllm" not in matcher.extract(text)

    # Autonomous registration of 'vllm'
    matcher.register_skill(
        skill_name="vllm",
        category="ai_genai",
        aliases=[r"\bvllm\b", r"\btensorrt[\s\-]llm\b"],
    )

    # After dynamic registration and recompilation
    skills_after = matcher.extract(text)
    assert "vllm" in skills_after
    assert matcher.categorise("vllm") == "ai_genai"


def test_skills_taxonomy_categories():
    """Verify multi-domain categories across AI, databases, audit, regulatory, and embedded."""
    matcher = SpanBlankingMatcher()

    assert matcher.categorise("llm") == "ai_genai"
    assert matcher.categorise("postgres") == "database"
    assert matcher.categorise("internal_audit") == "audit_risk"
    assert matcher.categorise("sox_itgc") == "audit_risk"
    assert matcher.categorise("mas_trm") == "regulatory"
    assert matcher.categorise("lgpd") == "regulatory"
    assert matcher.categorise("riscv_arm") == "embedded_firmware"
    assert matcher.categorise("safe_agile") == "agile_delivery"
