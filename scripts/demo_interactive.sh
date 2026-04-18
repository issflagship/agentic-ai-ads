#!/bin/bash

URL="http://127.0.0.1:8080"
API_KEY="super-secret-adtech-key"

# Colors for "Staff" UI feel
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${CYAN}🎯 [DEMO] Standard Advanced Workflow${NC}"
echo "Target: Data (8001) + Vision (VLM) + Compliance (8000)"
echo "----------------------------------------------------"

PAYLOAD=$(cat <<EOF
{
  "user_input": "Audit CAMP_789. Please check both its budget metrics and its visual creative compliance before confirming its status."
}
EOF
)

# 1. INITIAL HANDSHAKE
echo -e "${YELLOW}🚀 Sending request to AI Coordinator...${NC}"
RESPONSE=$(curl -s -X POST "$URL/chat" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD")

# Parse ID and Status
ID=$(echo $RESPONSE | jq -r '.session_id // .action_id')
STATUS=$(echo $RESPONSE | jq -r '.status')

if [ "$STATUS" == "PAUSED" ] && [ "$ID" != "null" ]; then
    echo -e "${GREEN}✅ Data Gathering Complete.${NC}"
    echo -e "${GREEN}✅ Vision Creative Scan Complete.${NC}"
    echo ""
    echo -e "${YELLOW}⚖️  GOVERNANCE GATE TRIGGERED${NC}"
    echo -e "Session ID: ${CYAN}$ID${NC} is awaiting your manual signature."
    echo "----------------------------------------------------"
    
    # 2. HUMAN INTERACTION
    echo -e "${CYAN}Please review the logs. If you approve the policy check...${NC}"
    read -p "👉 Press [ENTER] to sign-off and resume the audit..."
    
    echo -e "${YELLOW}⏳ Resuming Reasoning Engine...${NC}"
    
    # 3. THE RESUMPTION CALL
    FINAL=$(curl -s -X POST "$URL/decision/$ID?decision=approve" \
      -H "X-API-Key: $API_KEY")
    
    echo -e "----------------------------------------------------"
    echo -e "${GREEN}🏁 FINAL AGENT CONCLUSION:${NC}"
    echo "$FINAL" | jq -r '.response // "Error: Could not retrieve final response."'
else
    echo -e "----------------------------------------------------"
    echo -e "${GREEN}🏁 DIRECT CONCLUSION:${NC}"
    echo "$RESPONSE" | jq -r '.response // "Audit finished immediately or encountered an error."'
fi
