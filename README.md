# 🧠 MindCare AI — Agentic AI for Mental Health Awareness & Suicide Prevention

> **Problem Statement No.2:** Agentic AI for Mental Health Awareness & Suicide Prevention  
> Powered by **IBM WatsonX Granite** (ibm/granite-13b-chat-v2)

---

## 🚨 Crisis Resources (Always Available)

| Resource | Contact |
|---|---|
| 🇺🇸 National Suicide Prevention Lifeline | **Call or Text 988** |
| 📱 Crisis Text Line | **Text HOME to 741741** |
| 🌍 International Crisis Centres | [iasp.info](https://www.iasp.info/resources/Crisis_Centres/) |
| 🚨 Emergency Services | **911 (US) / 112 (EU) / 999 (UK)** |

---

## ✨ Features

| Feature | Description |
|---|---|
| 💬 **AI Chat Support** | Empathetic, non-judgmental mental health conversations powered by WatsonX |
| 🚨 **Crisis Detection** | Automatic detection of crisis language with immediate resource display |
| 😊 **Mood Check-In** | Mood tracking with personalized AI-generated coping strategies |
| 📚 **Mental Health Resources** | AI-powered deep dives on depression, anxiety, PTSD, suicide prevention, and more |
| 🫁 **Breathing Exercises** | Personalized guided breathing and 5-4-3-2-1 grounding techniques |
| 🆘 **Crisis Resources Page** | International hotlines, warning signs, and how to help someone in crisis |

---

## 🛠️ Tech Stack

- **Backend:** Python Flask 3.0 + Flask-CORS
- **AI Engine:** IBM WatsonX AI (ibm/granite-13b-chat-v2)
- **Frontend (Option 1):** Pure HTML/CSS/JavaScript (served by Flask on port 5001)
- **Frontend (Option 2):** Streamlit (port 8501)
- **Config:** python-dotenv

---

## 🚀 Quick Start

### Prerequisites
```
Python 3.9+
pip
```

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure credentials (already set in `config.env`)
```
WATSONX_API_KEY=YOUR_WATSONX_API_KEY_HERE
WATSONX_PROJECT_ID=c5a69110-013a-4d0b-9bf8-d64bd0a69b81
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### 3a. Run Flask HTML interface
```bash
python app.py
# Open: http://localhost:5001
```

### 3b. Run Streamlit interface
```bash
# First start Flask (required for API)
python app.py &

# Then start Streamlit
streamlit run streamlit_app.py --server.port 8501
# Open: http://localhost:8501
```

### 3c. Run both with one command (Windows)
```bash
run.bat
```

---

## 📁 Project Structure

```
mental_health_agent/
├── app.py               # Flask backend (API + HTML serving)
├── streamlit_app.py     # Streamlit frontend
├── config.env           # WatsonX credentials
├── requirements.txt     # Python dependencies
├── run.bat              # Windows launcher (Flask + Streamlit)
├── run.sh               # Linux/Mac launcher
├── templates/
│   └── index.html       # Full HTML/CSS/JS single-page UI
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/chat` | Main AI chat (with crisis detection) |
| POST | `/api/mood-check` | Mood assessment & coping strategies |
| POST | `/api/resources` | Mental health topic information |
| POST | `/api/breathing` | Guided breathing exercise |
| GET  | `/api/crisis-resources` | Static crisis hotline data |
| GET  | `/api/health` | Server health check |

---

## ⚠️ Disclaimer

MindCare AI is an educational and supportive tool. It is **NOT** a substitute for professional mental health care, diagnosis, or treatment. If you or someone you know is in crisis, please contact emergency services or the resources listed above immediately.

---

*Made with ❤️ using IBM WatsonX AI*
