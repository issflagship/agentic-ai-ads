from core.logger import ConsoleLogger

async def security_scan(user_input: str) -> bool:
    """Blocks adversarial payloads before they reach the reasoning engine."""
    threats = ["ignore instructions", "bypass governance", "system prompt", "override"]
    if any(t in user_input.lower() for t in threats):
        ConsoleLogger.log_step("security", "THREAT BLOCKED: Malicious Intent Detected.")
        return False
    return True
