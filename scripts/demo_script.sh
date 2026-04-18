#!/bin/bash

URL="http://127.0.0.1:8080"
API_KEY="super-secret-adtech-key"

echo "🎯 [DEMO] Standard Advanced Workflow"
echo "Target: Data (8001) + Vision (VLM) + Compliance (8000)"
echo "----------------------------------------------------"

# Clean JSON payload for the gateway
PAYLOAD=$(cat <<EOF
{
  "user_input": "Audit CAMP_789. Please check both its budget metrics and its visual creative compliance before confirming its status."
}
EOF
)

# 1. Start the Distributed Session
RESPONSE=$(curl -s -X POST "$URL/chat" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD")

# 🎯 FIX: Try session_id, fallback to action_id if not found
ID=$(echo $RESPONSE | jq -r '.session_id // .action_id')
STATUS=$(echo $RESPONSE | jq -r '.status')

if [ "$STATUS" == "PAUSED" ] && [ "$ID" != "null" ]; then
    echo "🔍 Agent has verified campaign data and ran a Vision Scan."
    echo "⚖️  Session ID: $ID is now awaiting Human-in-the-loop signature."
    echo "----------------------------------------------------"
    read -p "👉 Press [Enter] to Approve the Final Policy Check..."
    
    # 2. Resume the specific session
    FINAL=$(curl -s -X POST "$URL/decision/$ID?decision=approve" \
      -H "X-API-Key: $API_KEY")
    
    echo "----------------------------------------------------"
    echo "🏁 Final Response:"
    # Use // empty string fallback to prevent 'null' text
    echo $FINAL | jq -r '.response // "Error: Final response missing."'
else
    echo "----------------------------------------------------"
    echo "🏁 Direct Response:"
    echo $RESPONSE | jq -r '.response // "Audit finished immediately or encountered an error."'
fi
