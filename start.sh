#!/bin/bash

# Start script for CS470 Skin Analysis Project
# Starts both backend and frontend servers

# Read port configuration from environment or use defaults
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5500}"

echo "🚀 Starting CS470 Skin Analysis Application..."
echo ""
echo "📋 Configuration:"
echo "   Backend port:  $BACKEND_PORT"
echo "   Frontend port: $FRONTEND_PORT"
echo ""

# Check if running in Codespaces and remind about port visibility
if [ -n "$CODESPACE_NAME" ]; then
    echo "💡 Codespaces detected: If ports aren't public, manually set them in the PORTS tab"
    echo "   Or rebuild container for automatic public ports: Ctrl+Shift+P → 'Rebuild Container'"
    echo ""
fi

# Kill any existing servers on these ports
echo "📋 Checking for existing servers..."
pkill -f "uvicorn app.main:app" 2>/dev/null
pkill -f "http.server" 2>/dev/null
sleep 1

# Start backend in background
echo "🔧 Starting backend server (port $BACKEND_PORT)..."
cd /workspaces/skin470
uvicorn app.main:app --reload --host 0.0.0.0 --port $BACKEND_PORT &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Start frontend in background
echo "🎨 Starting frontend server (port $FRONTEND_PORT)..."
cd /workspaces/skin470/frontend
python3 -m http.server $FRONTEND_PORT &
FRONTEND_PID=$!

# Return to project root
cd /workspaces/skin470

echo ""
echo "✅ Both servers are running!"
echo ""
echo "📡 Backend API:  http://localhost:$BACKEND_PORT"
echo "🌐 Frontend UI:  http://localhost:$FRONTEND_PORT"
echo ""
echo "💡 To use different ports, run: BACKEND_PORT=9000 FRONTEND_PORT=6000 bash start.sh"
echo "🛑 To stop servers: pkill -f uvicorn && pkill -f 'python3 -m http.server'"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
