import uvicorn
from fastapi import FastAPI, HTTPException

app = FastAPI(title="AdTech Resource Server (REST)")

# Mock Database
CAMPAIGN_DB = {
    "CAMP_123": {"id": "CAMP_123", "name": "Winter Push", "roas": 1.1, "budget": 12000, "status": "ACTIVE"},
    "CAMP_999": {"id": "CAMP_999", "name": "Global Awareness", "roas": 0.8, "budget": 50000, "status": "ACTIVE"},
    "CAMP_789": {"id": "CAMP_789", "name": "Alpha Retargeting", "roas": 2.5, "budget": 5000, "status": "ACTIVE"}
}

@app.get("/campaign/{camp_id}")
async def get_campaign(camp_id: str):
    if camp_id not in CAMPAIGN_DB:
        raise HTTPException(status_code=404, detail="Campaign not found")
    print(f"📡 Serving metrics for {camp_id}")
    return CAMPAIGN_DB[camp_id]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
