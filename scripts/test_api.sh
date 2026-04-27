#!/bin/bash

# Test the API with the example diagram
echo "Testing API with example diagram..."

# Read the diagram file
DIAGRAM_CONTENT=$(cat _diagrams/d1.drawio)

# Make the API call
curl -X POST http://localhost:5002/api/parse-and-generate \
  -H "Content-Type: application/json" \
  -d "{\"content\": $(echo "$DIAGRAM_CONTENT" | jq -Rs .), \"provider\": \"ibm\"}" \
  | jq '.'

# Made with Bob
