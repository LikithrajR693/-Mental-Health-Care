#!/bin/bash
echo "============================================================"
echo "  MindCare AI - Mental Health Awareness & Suicide Prevention"
echo "============================================================"
echo ""

# Install dependencies
echo "[1/3] Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "[2/3] Starting Flask backend on port 5001..."
python app.py &
FLASK_PID=$!

sleep 3

echo "[3/3] Starting Streamlit frontend..."
echo ""
echo "Flask (HTML UI):   http://localhost:5001"
echo "Streamlit UI:      http://localhost:8501"
echo ""
streamlit run streamlit_app.py --server.port 8501 &
STREAMLIT_PID=$!

echo ""
echo "Press Ctrl+C to stop both servers."
wait $FLASK_PID $STREAMLIT_PID
