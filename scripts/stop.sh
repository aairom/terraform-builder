#!/bin/bash

# Terraform Builder - Stop Script
# Stops the Flask application running on port 5002

echo "🛑 Stopping Terraform Builder..."

# Find the process using port 5002
PID=$(lsof -ti:5002)

if [ -z "$PID" ]; then
    echo "❌ No process found running on port 5002"
    exit 1
fi

echo "📍 Found process $PID running on port 5002"

# Kill the process
kill -9 $PID

if [ $? -eq 0 ]; then
    echo "✅ Successfully stopped Terraform Builder (PID: $PID)"
else
    echo "❌ Failed to stop process $PID"
    exit 1
fi

# Verify the port is free
sleep 1
CHECK_PID=$(lsof -ti:5002)

if [ -z "$CHECK_PID" ]; then
    echo "✅ Port 5002 is now free"
else
    echo "⚠️  Warning: Port 5002 is still in use by process $CHECK_PID"
    exit 1
fi

echo "🎉 Terraform Builder stopped successfully!"

# Made with Bob
