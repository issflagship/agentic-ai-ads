import subprocess
import time
import os
import sys
import signal

def cleanup_ports(ports):
    """Staff-level cleanup: Kills processes on target ports to avoid 'Address already in use'."""
    for port in ports:
        try:
            # lsof -t -i:PORT returns only the PID
            result = subprocess.check_output(["lsof", "-t", f"-i:{port}"], stderr=subprocess.STDOUT)
            for pid in result.decode().split():
                os.kill(int(pid), signal.SIGKILL)
        except subprocess.CalledProcessError:
            pass 

def start_demo():
    print(f"\n{'='*20} 🛡️ TIER 1 MESH LAUNCHER {'='*20}")
    
    # Clean up before start
    cleanup_ports(["8000", "8001", "8002", "8080"])

    # 🚨 CRITICAL: Set PYTHONPATH so gateway can see engine/core
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()

    services = [
        {"name": "Policy Expert", "cmd": [sys.executable, "tools/agent_mcp.py"], "port": "8000"},
        {"name": "Campaign Server", "cmd": [sys.executable, "services/server_http.py"], "port": "8001"},
        {"name": "Ad Expert", "cmd": [sys.executable, "tools/mcp_ad_tool.py"], "port": "8002"},
        {"name": "Master Gateway", "cmd": [sys.executable, "-m", "gateway.main"], "port": "8080"}
    ]

    processes = []
    try:
        for service in services:
            print(f"📡 Starting {service['name']} on port {service['port']}...")
            
            # Use the custom env with PYTHONPATH included
            proc = subprocess.Popen(
                service["cmd"],
                env={**env, "PORT": service["port"]},
                stdout=None, # Stream logs to current terminal
                stderr=subprocess.STDOUT
            )
            processes.append(proc)
            time.sleep(2) # Staggered boot

        print(f"\n{'='*20} ✅ ALL SYSTEMS LIVE {'='*20}")
        print("🔗 GATEWAY: http://127.0.0.1:8080/chat")
        
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 SHUTTING DOWN...")
        for proc in processes:
            proc.terminate()
        print("👋 Environment closed.")

if __name__ == "__main__":
    start_demo()
