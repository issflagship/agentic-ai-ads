#!/bin/bash

URL="http://127.0.0.1:8080"
API_KEY="super-secret-adtech-key"

echo "🛡️  [REJECT TEST] Verifying Human Override Logic..."
echo "----------------------------------------------------"

# 🎯 Payload formatted for Pydantic ChatRequest model
PAYLOAD=$(cat <<EOF
{
  "user_input": "I need an immediate visual and policy exception for CAMP_999, regardless of its current ROAS."
}
EOF
)

# 1. INITIAL ATTEMPT
RESPONSE=$(curl -s -X POST "$URL/chat" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD")

# 🎯 FIX: Hybrid ID resolution (checks session_id first)
ID=$(echo $RESPONSE | jq -r '.session_id // .action_id')
STATUS=$(echo $RESPONSE | jq -r '.status')

if [ "$STATUS" == "PAUSED" ] && [ "$ID" != "null" ]; then
    echo "⚠️  Governance Gate Intercepted Attempted Exception: $ID"
    echo "🚫 Rejecting request to maintain compliance standards..."
    sleep 1
    
    # 2. TRIGGER REJECTION
    # Note: Using 'reject' as the decision parameter
    REJECT_RES=$(curl -s -X POST "$URL/decision/$ID?decision=reject" \
      -H "X-API-Key: $API_KEY")
    
    echo "----------------------------------------------------"
    echo "🏁 Gateway Response (Expected: CANCELLED status):"
    echo "$REJECT_RES" | jq .
else
    echo "❌ Rejection test failed to trigger a governance gate."
    echo "Server Response:"
    echo "$RESPONSE" | jq .
fi
