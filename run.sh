#!/bin/bash
# Run the complete GovCortexAI application

echo "====================================="
echo "  GovCortexAI Startup Script"
echo "====================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please copy .env.template to .env and fill in your credentials"
    exit 1
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -e . --quiet

echo ""
echo "====================================="
echo "Starting services..."
echo "====================================="

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    kill $API_PID 2>/dev/null
    kill $UI_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start FastAPI backend
echo ""
echo "🚀 Starting FastAPI backend on http://localhost:8000"
python src/api/main.py &
API_PID=$!
sleep 3

# Start Streamlit frontend
echo ""
echo "🎨 Starting Streamlit frontend on http://localhost:8501"
streamlit run src/ui/Home.py --server.port 8501 &
UI_PID=$!

echo ""
echo "====================================="
echo "✓ GovCortexAI is running!"
echo "====================================="
echo ""
echo "📱 Frontend: http://localhost:8501"
echo "🔧 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for processes
wait
