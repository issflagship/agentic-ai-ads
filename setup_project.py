import os
import shutil

def setup_structure():
    print("🏗️  Initializing Federated Agent Architecture...")
    
    # 1. Define the Lead Architect Hierarchy
    folders = [
        "gateway",   # Reasoning & Orchestration
        "tools",     # MCP Expert Wrappers
        "services",  # Data / Resource Tier
        "utils",     # Ingestion, Logging, & Helpers
        "scripts",   # Demo & Test Automation
        "logs",      # Process logs
        "data"       # Vector DBs / Persistent Storage
    ]
    
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"   Created folder: /{folder}")

    # 2. Production-Aligned File Relocation
    # Mapping your current files to their permanent homes
    moves = {
        "master_gateway.py": "gateway/master_gateway.py",
        "agent_mcp.py": "tools/agent_mcp.py",
        "mcp_ad_tool.py": "tools/mcp_ad_tool.py",
        "server_http.py": "services/server_http.py",
        "ingest.py": "utils/ingest.py",  # Moved to utils
        "demo_unified.sh": "scripts/demo_unified.sh",
        "stress_test.sh": "scripts/stress_test.sh",
        "reject_test.sh": "scripts/reject_test.sh",
        "run_all.py": "run_all.py" # Stays in root
    }

    for src, dst in moves.items():
        if os.path.exists(src):
            # If the file is already at the destination, don't move it
            if src == dst:
                continue
            shutil.move(src, dst)
            print(f"   🚚 Moved {src} -> {dst}")
        else:
            # Check if file is already in its destination folder
            if not os.path.exists(dst):
                print(f"   ⚠️  Skipped {src} (file not found)")

    # 3. Create .env template
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            f.write("GROQ_API_KEY=your_key_here\n")
            f.write("PORT=8080\n")
        print("   📄 Created .env template")

    print("\n✅ PROJECT ALIGNMENT COMPLETE")
    print("------------------------------------------------")
    print("📁 Root: run_all.py")
    print("📁 gateway/: Master Brain")
    print("📁 tools/: MCP Experts (Policy, Ads)")
    print("📁 services/: Resource Server (8001)")
    print("📁 utils/: Ingest Pipeline & Shared Helpers")
    print("------------------------------------------------")

if __name__ == "__main__":
    setup_structure()
