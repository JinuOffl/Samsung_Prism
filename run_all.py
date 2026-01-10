import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

services = [
    {
        "name": "Customer",
        "cwd": os.path.join(BASE_DIR, "customer_intelligence", "src"),
        "cmd": [
            sys.executable, "-m", "uvicorn",
            "customer.backend.app:app",
            "--port", "8000"
        ]
    },
    {
        "name": "Digital Twin",
        "cwd": os.path.join(BASE_DIR, "digital_twin", "twin", "src"),
        "cmd": [
            sys.executable, "-m", "uvicorn",
            "twin.backend.api:app",
            "--port", "8001"
        ]
    },
    {
        "name": "Feedback Crew",
        "cwd": os.path.join(BASE_DIR, "self_feedback", "src"),
        "cmd": [
            sys.executable, "-m", "uvicorn",
            "new_crew.backend.app:app",
            "--port", "8002"
        ]
    },
    {
        "name": "One Last Time",
        "cwd": os.path.join(BASE_DIR, "war_simulation", "src"),
        "cmd": [
            sys.executable, "-m", "uvicorn",
            "backend.app:app",
            "--port", "8003"
        ]
    },
    {
        "name": "Samsung Prism",
        "cwd": os.path.join(BASE_DIR, "competitor_analysis", "src"),
        "cmd": [
            sys.executable, "-m", "uvicorn",
            "samsung_prism.backend.app:app",
            "--port", "8004"
        ]
    }
]

processes = []

for svc in services:
    print(f"\n🚀 Starting {svc['name']}")
    print(f"📁 cwd: {svc['cwd']}")

    p = subprocess.Popen(
        svc["cmd"],
        cwd=svc["cwd"]
    )
    processes.append(p)

print("\n✅ All services running (Windows-safe mode)")

for p in processes:
    p.wait()
