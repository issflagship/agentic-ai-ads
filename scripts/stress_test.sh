#!/bin/bash

URL="http://127.0.0.1:8080"
API_KEY="super-secret-adtech-key"

echo "🚀 [ADVANCED STRESS TEST] Testing Multi-Modal & Reflection Logic..."
echo "----------------------------------------------------"

# 🎯 Payload matches the Pydantic ChatRequest model in main.py
PAYLOAD=$(cat <<EOF
{
  "user_input": "Perform a comprehensive audit on CAMP_123. Verify campaign metrics, perform a visual creative scan, and check against the 2026 Governance Policy."
}
EOF
)

# 1. INITIAL CALL
RESPONSE=$(curl -s -X POST "$URL/chat" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD")

echo "📥 Initial Response Received."

# 2. RECURSIVE APPROVAL LOOP
while : ; do
    STATUS=$(echo $RESPONSE | jq -r '.status')
    
    # 🎯 FIX: Check session_id first, then fallback to action_id
    ID=$(echo $RESPONSE | jq -r '.session_id // .action_id')

    if [ "$STATUS" == "PAUSED" ]; then
        if [ "$ID" == "null" ]; then
            echo "❌ ERROR: Status is PAUSED but no ID was found in response."
            echo "Response: $RESPONSE"
            exit 1
        fi

        echo "⚖️ Governance Gate: Session $ID triggered. Approving..."
        sleep 1
        
        # Resume the audit
        RESPONSE=$(curl -s -X POST "$URL/decision/$ID?decision=approve" \
          -H "X-API-Key: $API_KEY")
    else
        echo "🏁 Final Agent Conclusion:"
        echo "$RESPONSE" | jq .
        break
    fi
done
