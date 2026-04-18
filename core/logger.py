class ConsoleLogger:
    @staticmethod
    def header(title):
        print(f"\n\033[95m{'='*25} {title.upper()} {'='*25}\033[0m")
    
    @staticmethod
    def success(message):
        print(f"\033[92m[SUCCESS] ✅ {message}\033[0m")

    @staticmethod
    def error(message):
        print(f"\033[91m[ERROR] ❌ {message}\033[0m")

    @staticmethod
    def log_step(step, content):
        colors = {
            "security": "\033[41m\033[37m", 
            "reflection": "\033[91m",       
            "parallel": "\033[93m",         
            "tool": "\033[92m",             
            "cache": "\033[96m",            
            "loop": "\033[94m",
            "reset": "\033[0m"
        }
        tag = colors.get(step, colors["reset"])
        print(f"{tag}[{step.upper()}]{colors['reset']} {content}")
