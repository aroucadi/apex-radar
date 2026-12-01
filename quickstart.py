#!/usr/bin/env python3
"""
quickstart.py — One-Click Setup & Launch Script for Apex Radar.

Designed to get any developer or contractor up and running in under 30 seconds
with zero manual configuration or prior setup.
Works across Windows, macOS, and Linux using Python 3 stdlib.
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

BANNER = r"""
    ___    ____  _______  __   ____  ___    ____  ___    ____ 
   /   |  / __ \/ ____/ |/ /  / __ \/   |  / __ \/   |  / __ \
  / /| | / /_/ / __/  |   /  / /_/ / /| | / / / / /| | / /_/ /
 / ___ |/ ____/ /___ /   |  / _, _/ ___ |/ /_/ / ___ |/ _, _/ 
/_/  |_/_/   /_____//_/|_| /_/ |_/_/  |_/_____/_/  |_/_/ |_|  
                                                              
 > Autonomous High-Ticket Remote Contract & Mandate Intelligence Engine
"""

def print_step(step_num: int, message: str) -> None:
    print(f"\n\033[1;36m[{step_num}/4]\033[0m \033[1m{message}\033[0m")

def print_success(message: str) -> None:
    print(f"  \033[1;32m✓\033[0m {message}")

def print_warning(message: str) -> None:
    print(f"  \033[1;33m!\033[0m {message}")

def print_error(message: str) -> None:
    print(f"  \033[1;31m✗\033[0m {message}")

def check_python_version() -> None:
    major, minor = sys.version_info[:2]
    if (major, minor) < (3, 10):
        print_error(f"Python 3.10+ is required. Found Python {major}.{minor}.")
        sys.exit(1)
    print_success(f"Python {major}.{minor} detected.")

def ensure_dependencies() -> None:
    print_step(1, "Checking Python dependencies...")
    try:
        import fastapi
        import uvicorn
        import pydantic
        import httpx
        import bs4
        print_success("Core dependencies are already installed.")
    except ImportError:
        print_warning("Missing dependencies. Installing requirements...")
        req_file = Path(__file__).parent / "requirements.txt"
        if not req_file.exists():
            print_error("requirements.txt not found.")
            sys.exit(1)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(req_file)])
        print_success("All dependencies installed successfully.")

def ensure_environment() -> None:
    print_step(2, "Configuring local environment...")
    env_file = Path(__file__).parent / ".env"
    env_example = Path(__file__).parent / ".env.example"
    
    if not env_file.exists() and env_example.exists():
        env_file.write_text(env_example.read_text(encoding="utf-8"), encoding="utf-8")
        print_success("Created .env from .env.example (configured for local SQLite).")
    else:
        print_success("Local environment configuration verified.")

def seed_sample_data_if_needed() -> None:
    print_step(3, "Initializing local database & demo leads...")
    try:
        from src.storage.database import Database
        from src.models.user_profile import UserProfile
        from src.models.lead import ContractLead, Compensation
        from datetime import datetime, timezone
        
        db = Database()
        leads = db.get_leads(limit=5)
        if not leads:
            print_warning("Database empty. Seeding high-yield demo leads...")
            demo_lead = ContractLead(
                posting_id="demo_swiss_ai_lead",
                source_platform="swissdevjobs",
                external_id="sdj_9981",
                title="Lead AI & GenAI Systems Architect (Contract)",
                company="FinTech Zurich AG",
                url="https://swissdevjobs.ch/jobs/demo",
                region="switzerland",
                location_raw="Zurich, Switzerland (Hybrid / Remote)",
                workplace_type="hybrid",
                contract_type="contract",
                compensation=Compensation(
                    currency="CHF",
                    daily_rate_eur=1450.0,
                    is_high_yield=True,
                    raw_str="1450 CHF / day",
                ),
                full_description="Leading the enterprise generative AI delivery squad. Scaled microservices, LLM orchestration, and cloud architecture across Swiss private banking corridors.",
                published_date=datetime.now(timezone.utc),
            )
            db.save_lead(demo_lead)
            print_success("Seeded initial sample mandates.")
        else:
            print_success(f"Database contains {len(leads)} active contracts.")
    except Exception as e:
        print_warning(f"Note: Local database check: {e}")

def launch_server() -> None:
    print_step(4, "Launching Apex Radar Cockpit...")
    port = int(os.environ.get("PORT", "8080"))
    url = f"http://localhost:{port}"
    
    print("\n" + "=" * 65)
    print(f"  \033[1;32m⚡ Apex Radar is live!\033[0m")
    print(f"  Cockpit URL:   \033[1;36m{url}\033[0m")
    print(f"  API Docs:      \033[1;36m{url}/docs\033[0m")
    print("  Shortcut:      Press \033[1;33mP\033[0m in the UI to probe any job URL")
    print("  Press Ctrl+C to stop the server.")
    print("=" * 65 + "\n")
    
    # Auto-open browser after a short delay
    def open_browser():
        time.sleep(1.2)
        try:
            webbrowser.open(url)
        except Exception:
            pass
            
    import threading
    threading.Thread(target=open_browser, daemon=True).start()
    
    import uvicorn
    uvicorn.run("src.ui.app:app", host="0.0.0.0", port=port, log_level="info")

def main() -> None:
    # Set Windows console to UTF-8
    if sys.platform == "win32":
        try:
            os.system("chcp 65001 > nul")
        except Exception:
            pass

    print(BANNER)
    check_python_version()
    ensure_dependencies()
    ensure_environment()
    seed_sample_data_if_needed()
    launch_server()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n\033[1;33mApex Radar stopped. Happy hunting!\033[0m\n")
        sys.exit(0)
