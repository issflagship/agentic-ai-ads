import uvicorn
import os

if __name__ == "__main__":
    # This ensures that when you run 'python -m gateway', it starts the app
    uvicorn.run("gateway.main:app", host="0.0.0.0", port=8080, reload=False)
