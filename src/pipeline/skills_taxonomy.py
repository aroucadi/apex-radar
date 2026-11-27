"""Dynamic Skills Taxonomy & Autonomous Competency Registry.

Stores standardized, multi-domain technology and business competencies across:
- AI & GenAI (LLMs, RAG, Agents, MCP, Prompt Engineering, Fine-Tuning)
- Machine Learning & Data Science (PyTorch, TensorFlow, MLOps, Hugging Face)
- Data Processing & Streaming (Spark, PySpark, Kafka, Flink)
- Cloud & Infrastructure (AWS, Azure, GCP, Kubernetes, Docker, Terraform)
- Data Warehousing & Lakehouse (Snowflake, Databricks, BigQuery, Redshift)
- Modern Data Stack (dbt, Airflow, ETL/ELT)
- Databases (PostgreSQL, MySQL, MongoDB, Elasticsearch, Redis)
- Programming Languages (Python, TypeScript, SQL, Java, Go, Rust, C#, C++, R)
- BI & Analytics (Power BI, Tableau, Looker)
- Audit & Risk Governance (SOX 404, ITGC, Internal Audit, COBIT, COSO, IFRS)
- Regulatory Compliance (LGPD, GDPR, BACEN Res 4893, MAS TRM Guidelines, FINMA)
- Information Security (Zero Trust, Cloud Security, SIEM, DevSecOps, Virtual CISO)
- Enterprise Agile & Delivery (SAFe, LeSS, Scrum, Jira, MCP Developer Bridges)
- Semiconductor & Embedded (RISC-V, ARM Architecture, Embedded Linux, PCIe)

Supports autonomous, dynamic runtime extension without code modification.
"""

import json
import logging
from pathlib import Path
from typing import Any

from src.config import DATA_DIR

logger = logging.getLogger(__name__)


class SkillsTaxonomyRegistry:
    """Persistent catalog of dynamically discovered and calibrated professional competencies."""

    DEFAULT_REGISTRY_PATH = DATA_DIR / "skills_registry.json"

    INITIAL_TAXONOMY: dict[str, dict[str, Any]] = {
        # AI, GenAI & Agentic Systems
        "llm": {"cat": "ai_genai", "aliases": [r"\bllm\b", r"\bllms\b", r"\blarge language models?\b"]},
        "genai": {"cat": "ai_genai", "aliases": [r"\bgenai\b", r"\bgenerative ai\b", r"\bgen\s*ai\b"]},
        "rag": {"cat": "ai_genai", "aliases": [r"\brag\b", r"\bretrieval[\s\-]augmented generation\b"]},
        "mcp": {"cat": "ai_genai", "aliases": [r"\bmcp\b", r"\bmodel context protocol\b"]},
        "agentic": {"cat": "ai_genai", "aliases": [r"\bagentic\b", r"\bai agents?\b", r"\bautonomous agents?\b"]},
        "prompt_eng": {"cat": "ai_genai", "aliases": [r"\bprompt engineering\b", r"\bprompt design\b"]},
        "vector_db": {"cat": "ai_genai", "aliases": [r"\bvector db\b", r"\bvector database\b", r"\bpinecone\b", r"\bweaviate\b", r"\bchromadb\b", r"\bmilvus\b", r"\bqdrant\b"]},
        "langchain": {"cat": "ai_genai", "aliases": [r"\blangchain\b", r"\blanggraph\b"]},
        "llamaindex": {"cat": "ai_genai", "aliases": [r"\bllamaindex\b"]},
        "lora_finetuning": {"cat": "ai_genai", "aliases": [r"\blora\b(?!wan)", r"\bqlora\b", r"\bfine[\s\-]tuning\b", r"\bpeft\b"]},

        # ML & Data Science
        "pytorch": {"cat": "ml_datascience", "aliases": [r"\bpytorch\b"]},
        "tensorflow": {"cat": "ml_datascience", "aliases": [r"\btensorflow\b", r"\bkeras\b"]},
        "sklearn": {"cat": "ml_datascience", "aliases": [r"\bscikit[\s\-]learn\b", r"\bsklearn\b"]},
        "mlops": {"cat": "ml_datascience", "aliases": [r"\bmlops\b", r"\bmlflow\b", r"\bwandb\b", r"\bmodel serving\b"]},
        "nlp": {"cat": "ml_datascience", "aliases": [r"\bnlp\b", r"\bnatural language processing\b", r"\bhugging\s*face\b", r"\btransformers\b"]},
        "computer_vision": {"cat": "ml_datascience", "aliases": [r"\bcomputer vision\b", r"\bopencv\b"]},

        # Data Processing & Streaming
        "spark": {"cat": "processing", "aliases": [r"\bapache spark\b", r"\bpyspark\b", r"\bspark\b"]},
        "kafka": {"cat": "streaming", "aliases": [r"\bapache kafka\b", r"\bkafka\b"]},
        "flink": {"cat": "streaming", "aliases": [r"\bapache flink\b", r"\bflink\b"]},
        "hadoop": {"cat": "legacy_bigdata", "aliases": [r"\bhadoop\b", r"\bhdfs\b", r"\bhive\b", r"\bmapreduce\b"]},

        # Data Warehouses & Lakehouses
        "databricks": {"cat": "lakehouse", "aliases": [r"\bdatabricks\b", r"\bdelta lake\b", r"\bunity catalog\b"]},
        "snowflake": {"cat": "warehouse", "aliases": [r"\bsnowflake\b"]},
        "bigquery": {"cat": "warehouse", "aliases": [r"\bbigquery\b", r"\bgcq bigquery\b"]},
        "redshift": {"cat": "warehouse", "aliases": [r"\bamazon redshift\b", r"\bredshift\b"]},
        "synapse": {"cat": "warehouse", "aliases": [r"\bazure synapse\b", r"\bsynapse\b"]},
        "clickhouse": {"cat": "warehouse", "aliases": [r"\bclickhouse\b"]},

        # Modern Data Stack & Transformation
        "dbt": {"cat": "transform", "aliases": [r"\bdbt\b", r"\bdata build tool\b", r"\bdbt core\b", r"\bdbt cloud\b"]},
        "airflow": {"cat": "orchestration", "aliases": [r"\bapache airflow\b", r"\bairflow\b"]},
        "etl": {"cat": "data_engineering", "aliases": [r"\betl\b", r"\belt\b", r"\bdata pipeline\b", r"\bdata lakehouse\b"]},
        "data_modeling": {"cat": "data_engineering", "aliases": [r"\bdata vault\b", r"\bdimensional modeling\b", r"\bstar schema\b"]},

        # Databases
        "postgres": {"cat": "database", "aliases": [r"\bpostgresql\b", r"\bpostgres\b"]},
        "mysql": {"cat": "database", "aliases": [r"\bmysql\b"]},
        "mssql": {"cat": "database", "aliases": [r"\bsql server\b", r"\bt[\s\-]sql\b", r"\bms sql\b"]},
        "oracle": {"cat": "database", "aliases": [r"\boracle\s*(?:db|database)?\b", r"\bpl[\s\/]sql\b"]},
        "mongodb": {"cat": "database", "aliases": [r"\bmongodb\b", r"\bmongo\b"]},
        "elastic": {"cat": "database", "aliases": [r"\belasticsearch\b", r"\belastic\b", r"\belk stack\b"]},
        "redis": {"cat": "database", "aliases": [r"\bredis\b"]},

        # Cloud & DevOps
        "aws": {"cat": "cloud", "aliases": [r"\baws\b", r"\bamazon web services\b"]},
        "azure": {"cat": "cloud", "aliases": [r"\bazure\b", r"\bmicrosoft azure\b", r"\bdata factory\b"]},
        "gcp": {"cat": "cloud", "aliases": [r"\bgcp\b", r"\bgoogle cloud\b", r"\bgoogle cloud platform\b"]},
        "docker": {"cat": "devops", "aliases": [r"\bdocker\b", r"\bcontainerization\b"]},
        "kubernetes": {"cat": "devops", "aliases": [r"\bkubernetes\b", r"\bk8s\b"]},
        "terraform": {"cat": "devops", "aliases": [r"\bterraform\b", r"\biac\b", r"\binfrastructure as code\b"]},
        "cicd": {"cat": "devops", "aliases": [r"\bci[\s\/]cd\b", r"\bjenkins\b", r"\bgithub actions\b", r"\bgitlab ci\b"]},
        "git": {"cat": "devops", "aliases": [r"\bgit\b", r"\bgithub\b", r"\bgitlab\b"]},

        # Languages
        "python": {"cat": "language", "aliases": [r"\bpython\b", r"\bpython3\b"]},
        "typescript": {"cat": "language", "aliases": [r"\btypescript\b", r"\bts\b"]},
        "javascript": {"cat": "language", "aliases": [r"\bjavascript\b", r"\bjs\b", r"\bnode\.?js\b", r"\breact\b"]},
        "sql": {"cat": "language", "aliases": [r"\bsql\b"]},
        "java": {"cat": "language", "aliases": [r"\bjava\b(?!script)"]},
        "scala": {"cat": "language", "aliases": [r"\bscala\b"]},
        "go_lang": {"cat": "language", "aliases": [r"\bgolang\b", r"\bgo language\b", r"\bgo\b(?=\s+(?:developer|engineer|backend))"]},
        "rust": {"cat": "language", "aliases": [r"\brust\b", r"\brustlang\b"]},
        "csharp": {"cat": "language", "aliases": [r"\bc#\b", r"\bcsharp\b", r"\b\.net\b"]},
        "cpp": {"cat": "language", "aliases": [r"\bc\+\+\b"]},
        "r_lang": {"cat": "language", "aliases": [r"(?<=[ ,/(])r(?=[ ,/)])"]},

        # BI & Analytics
        "powerbi": {"cat": "bi", "aliases": [r"\bpower\s*bi\b", r"\bdax\b", r"\bpowerquery\b"]},
        "tableau": {"cat": "bi", "aliases": [r"\btableau\b"]},
        "looker": {"cat": "bi", "aliases": [r"\blooker\b", r"\blookml\b"]},
        "qlik": {"cat": "bi", "aliases": [r"\bqlik\b", r"\bqliksense\b"]},
        "excel": {"cat": "bi", "aliases": [r"\bexcel\b", r"\badvanced excel\b"]},

        # Audit, Governance & Risk
        "internal_audit": {"cat": "audit_risk", "aliases": [r"\binternal audit\b", r"\baudit lead\b", r"\bhead of audit\b"]},
        "sox_itgc": {"cat": "audit_risk", "aliases": [r"\bsox\b", r"\bsox 404\b", r"\bitgc\b", r"\bit general controls\b", r"\bsarbanes[\s\-]oxley\b"]},
        "risk_governance": {"cat": "audit_risk", "aliases": [r"\brisk assessment\b", r"\berm\b", r"\benterprise risk management\b", r"\bcoso\b", r"\bcobit\b"]},
        "internal_controls": {"cat": "audit_risk", "aliases": [r"\binternal controls\b", r"\bcontrol testing\b", r"\bifrs\b"]},
        "tprm": {"cat": "audit_risk", "aliases": [r"\btprm\b", r"\bthird[\s\-]party risk management\b", r"\bvendor risk\b"]},

        # Regulatory Frameworks
        "lgpd": {"cat": "regulatory", "aliases": [r"\blgpd\b", r"\blei geral de prote[çc][ãa]o de dados\b"]},
        "gdpr": {"cat": "regulatory", "aliases": [r"\bgdpr\b", r"\bdsgvo\b", r"\bdpo\b"]},
        "bacen_4893": {"cat": "regulatory", "aliases": [r"\bbacen\b", r"\bbacen resolu[çc][ãa]o 4893\b", r"\bbanco central\b"]},
        "mas_trm": {"cat": "regulatory", "aliases": [r"\bmas trm\b", r"\btechnology risk management\b", r"\bmonetary authority of singapore\b"]},
        "finma": {"cat": "regulatory", "aliases": [r"\bfinma\b", r"\bswiss banking act\b"]},

        # Information Security
        "zero_trust": {"cat": "security", "aliases": [r"\bzero[\s\-]trust\b", r"\bzero trust architecture\b"]},
        "cloud_security": {"cat": "security", "aliases": [r"\bcloud security\b", r"\baws security\b", r"\bazure security\b", r"\bdevsecops\b"]},
        "virtual_ciso": {"cat": "security", "aliases": [r"\bciso\b", r"\bvirtual ciso\b", r"\bfractional ciso\b", r"\bchief information security officer\b"]},
        "soc2_iso": {"cat": "security", "aliases": [r"\bsoc2\b", r"\bsoc\s*2\s*type\s*ii\b", r"\biso\s*27001\b"]},
        "secops": {"cat": "security", "aliases": [r"\bsecops\b", r"\bsiem\b", r"\bincident response\b", r"\bthreat modeling\b"]},

        # Enterprise Agile & Delivery
        "safe_agile": {"cat": "agile_delivery", "aliases": [r"\bsafe\b", r"\bless\b", r"\bscaled agile\b", r"\bagile coach\b", r"\bpi planning\b"]},
        "delivery_lead": {"cat": "agile_delivery", "aliases": [r"\bdelivery lead\b", r"\btechnical delivery lead\b", r"\bprogram director\b", r"\bhead of delivery\b"]},
        "jira_confluence": {"cat": "agile_delivery", "aliases": [r"\bjira\b", r"\bconfluence\b", r"\batlassian\b"]},

        # Semiconductor & Embedded
        "riscv_arm": {"cat": "embedded_firmware", "aliases": [r"\brisc[\s\-]v\b", r"\barm architecture\b", r"\barm trustzone\b", r"\btrustzone\b"]},
        "firmware": {"cat": "embedded_firmware", "aliases": [r"\bfirmware\b", r"\bembedded systems?\b", r"\bembedded linux\b", r"\brtos\b"]},
        "pcie_asic": {"cat": "embedded_firmware", "aliases": [r"\bpcie\b", r"\bnvme\b", r"\basic bringup\b", r"\bsemiconductor\b", r"\biso 26262\b"]},
    }

    def __init__(self, registry_path: Path | str | None = None):
        self.path = Path(registry_path or self.DEFAULT_REGISTRY_PATH)
        self.taxonomy = self._load_taxonomy()

    def _load_taxonomy(self) -> dict[str, dict[str, Any]]:
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Merge initial taxonomy so default competencies are always present
                    for k, v in self.INITIAL_TAXONOMY.items():
                        if k not in data:
                            data[k] = v
                    return data
            except Exception as e:
                logger.warning(f"Failed to load skills taxonomy from {self.path}: {e}")
        return dict(self.INITIAL_TAXONOMY)

    def save_registry(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.taxonomy, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save skills taxonomy registry: {e}")

    def get_all_skills(self) -> dict[str, dict[str, Any]]:
        return self.taxonomy

    def get_category(self, skill_key: str) -> str:
        return self.taxonomy.get(skill_key.lower().strip(), {}).get("cat", "other")

    def register_skill(self, skill_name: str, category: str, aliases: list[str]) -> None:
        """Autonomously learn and register a new skill into the persistent taxonomy."""
        key = skill_name.lower().strip()
        self.taxonomy[key] = {
            "cat": category.lower().strip(),
            "aliases": aliases,
        }
        self.save_registry()
        logger.info(f"SkillsTaxonomyRegistry: Dynamically learned new skill '{key}' in category '{category}'.")

    def register_skills_batch(self, skills: dict[str, dict[str, Any]]) -> None:
        """Register a batch of dynamically learned skills."""
        for k, v in skills.items():
            key = k.lower().strip()
            self.taxonomy[key] = {
                "cat": v.get("cat", "other").lower().strip(),
                "aliases": v.get("aliases", [k]),
            }
        self.save_registry()
        logger.info(f"SkillsTaxonomyRegistry: Dynamically registered {len(skills)} skills.")
