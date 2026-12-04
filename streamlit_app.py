"""
MindCare — Agentic AI for Mental Health Awareness & Suicide Prevention
Streamlit frontend that communicates with the Flask backend.
"""

import streamlit as st
import requests
import json
from datetime import datetime

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MindCare AI — Mental Health Support",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

FLASK_BASE = "http://localhost:5001"

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
}
[data-testid="stSidebar"] * { color: #e0e0e0 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label { color: #a0c4ff !important; }

/* ── Main background ── */
.main { background: linear-gradient(135deg, #f0f4ff 0%, #fdf0ff 100%); }

/* ── Header ── */
.mindcare-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem 2.5rem;
    border-radius: 16px;
    color: white;
    text-align: center;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(102,126,234,0.3);
}
.mindcare-header h1 { font-size: 2.4rem; font-weight: 700; margin: 0; }
.mindcare-header p { font-size: 1rem; margin: 0.4rem 0 0; opacity: 0.9; }

/* ── Crisis banner ── */
.crisis-banner {
    background: linear-gradient(135deg, #ff416c, #ff4b2b);
    color: white !important;
    padding: 1rem 1.5rem;
    border-radius: 12px;
    margin-bottom: 1.2rem;
    font-weight: 600;
    font-size: 0.95rem;
    box-shadow: 0 4px 16px rgba(255,65,108,0.35);
}
.crisis-banner a { color: #fff !important; text-decoration: underline; }

/* ── Chat messages ── */
.chat-container {
    max-height: 480px;
    overflow-y: auto;
    padding: 0.8rem;
    background: rgba(255,255,255,0.7);
    border-radius: 14px;
    border: 1px solid #e0d7ff;
    margin-bottom: 1rem;
}
.user-msg {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 0.8rem 1.1rem;
    border-radius: 16px 16px 4px 16px;
    margin: 0.5rem 0 0.5rem 20%;
    font-size: 0.93rem;
    line-height: 1.55;
    box-shadow: 0 2px 8px rgba(102,126,234,0.2);
}
.bot-msg {
    background: white;
    color: #2d2d2d;
    padding: 0.8rem 1.1rem;
    border-radius: 16px 16px 16px 4px;
    margin: 0.5rem 20% 0.5rem 0;
    font-size: 0.93rem;
    line-height: 1.6;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    border: 1px solid #f0e8ff;
    white-space: pre-wrap;
}
.bot-msg.crisis {
    border-left: 4px solid #ff416c;
    background: #fff5f5;
}
.msg-ts { font-size: 0.72rem; color: #aaa; margin-top: 0.25rem; }

/* ── Cards ── */
.feature-card {
    background: white;
    border-radius: 14px;
    padding: 1.5rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.07);
    border: 1px solid #ede9fe;
    height: 100%;
}
.feature-card h3 { color: #5b4fcf; font-size: 1rem; margin: 0 0 0.6rem; }
.feature-card p  { color: #666; font-size: 0.88rem; margin: 0; }

/* ── Resource box ── */
.resource-box {
    background: white;
    border-radius: 12px;
    padding: 1.4rem;
    white-space: pre-wrap;
    font-size: 0.9rem;
    line-height: 1.65;
    color: #2d2d2d;
    border: 1px solid #e0d7ff;
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

/* ── Mood badge ── */
.mood-badge {
    display: inline-block;
    padding: 0.3rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    color: white;
    margin-bottom: 0.8rem;
}

/* ── Buttons ── */
div[data-testid="stButton"] > button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s;
}
div[data-testid="stButton"] > button:hover { transform: translateY(-1px); }

/* ── Scrollbar ── */
.chat-container::-webkit-scrollbar { width: 5px; }
.chat-container::-webkit-scrollbar-thumb { background: #c4b5fd; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "mood_log" not in st.session_state:
    st.session_state.mood_log = []


# ── Helpers ───────────────────────────────────────────────────────────────────
def api_post(endpoint: str, payload: dict) -> dict:
    try:
        r = requests.post(f"{FLASK_BASE}{endpoint}", json=payload, timeout=90)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to MindCare server. Please ensure the Flask app is running on port 5001."}
    except Exception as exc:
        return {"error": str(exc)}


def mood_color(level: int) -> str:
    if level <= 3:   return "#ef4444"
    if level <= 5:   return "#f97316"
    if level <= 7:   return "#eab308"
    return "#22c55e"


def mood_label(level: int) -> str:
    if level <= 2:   return "😔 Very Low"
    if level <= 4:   return "😟 Low"
    if level <= 6:   return "😐 Moderate"
    if level <= 8:   return "😊 Good"
    return "😄 Excellent"


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 MindCare AI")
    st.markdown("*Agentic AI for Mental Health Awareness & Suicide Prevention*")
    st.divider()

    page = st.selectbox(
        "Navigate",
        ["💬 Chat Support", "😊 Mood Check-In", "📚 Mental Health Resources",
         "🫁 Breathing Exercise", "🆘 Crisis Resources"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### 🆘 Immediate Help")
    st.error("**988** — Suicide & Crisis Lifeline\n\n**Text HOME** to 741741\n\n**911** — Emergency")

    st.divider()
    st.markdown("### ℹ️ About")
    st.info(
        "MindCare AI is powered by IBM WatsonX Granite. "
        "It is NOT a substitute for professional mental health care. "
        "Always consult a licensed professional for clinical concerns."
    )

    st.divider()
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()

    # Server status indicator
    try:
        r = requests.get(f"{FLASK_BASE}/api/health", timeout=5)
        if r.status_code == 200:
            st.success("🟢 AI Server: Online")
        else:
            st.warning("🟡 AI Server: Degraded")
    except Exception:
        st.error("🔴 AI Server: Offline\nRun `python app.py` first.")


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="mindcare-header">
  <h1>🧠 MindCare AI</h1>
  <p>Agentic AI for Mental Health Awareness & Suicide Prevention — Powered by IBM WatsonX</p>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Chat Support
# ══════════════════════════════════════════════════════════════════════════════
if page == "💬 Chat Support":
    st.markdown("### 💬 Chat with MindCare")
    st.caption("Share what's on your mind. I'm here to listen and support you.")

    # Render chat history
    if st.session_state.chat_history:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f'<div class="user-msg">👤 {msg["content"]}<div class="msg-ts">{msg.get("ts","")}</div></div>'
            else:
                cls = "bot-msg crisis" if msg.get("is_crisis") else "bot-msg"
                chat_html += f'<div class="{cls}">🧠 {msg["content"]}<div class="msg-ts">{msg.get("ts","")}</div></div>'
        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center;padding:2rem;color:#9980d4;font-size:0.95rem;">
          💜 Hello! I'm MindCare, your compassionate AI mental health companion.<br>
          How are you feeling today? I'm here to listen without judgment.
        </div>""", unsafe_allow_html=True)

    # Input form
    with st.form("chat_form", clear_on_submit=True):
        col1, col2 = st.columns([5, 1])
        with col1:
            user_input = st.text_area(
                "Your message",
                placeholder="How are you feeling today? Share anything on your mind...",
                height=90,
                label_visibility="collapsed",
            )
        with col2:
            st.write("")
            submitted = st.form_submit_button("Send 💬", use_container_width=True)

    if submitted and user_input.strip():
        ts = datetime.now().strftime("%H:%M")
        st.session_state.chat_history.append(
            {"role": "user", "content": user_input.strip(), "ts": ts}
        )

        with st.spinner("MindCare is thinking..."):
            result = api_post("/api/chat", {"message": user_input.strip()})

        if "error" in result:
            reply = result["error"]
            is_crisis = False
        else:
            reply = result.get("reply", "I'm here for you.")
            is_crisis = result.get("is_crisis", False)

        if is_crisis:
            st.markdown("""
            <div class="crisis-banner">
            🆘 <strong>Crisis Support Detected:</strong> You're not alone.
            Call <strong>988</strong> (US Lifeline) · Text <strong>HOME to 741741</strong> · Emergency: <strong>911</strong>
            · <a href="https://www.iasp.info/resources/Crisis_Centres/" target="_blank">International Crisis Centres</a>
            </div>""", unsafe_allow_html=True)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": reply, "ts": ts, "is_crisis": is_crisis}
        )
        st.rerun()

    # Suggested prompts
    st.markdown("#### 💡 Try asking:")
    cols = st.columns(3)
    suggestions = [
        "I'm feeling overwhelmed and anxious",
        "How can I cope with grief?",
        "What is depression and how is it treated?",
        "I can't sleep and feel hopeless",
        "How do I help a friend in crisis?",
        "Tips for building mental resilience",
    ]
    for i, s in enumerate(suggestions):
        with cols[i % 3]:
            if st.button(s, key=f"sug_{i}", use_container_width=True):
                ts = datetime.now().strftime("%H:%M")
                st.session_state.chat_history.append({"role": "user", "content": s, "ts": ts})
                with st.spinner("MindCare is thinking..."):
                    result = api_post("/api/chat", {"message": s})
                reply = result.get("reply", result.get("error", "Sorry, something went wrong."))
                st.session_state.chat_history.append({
                    "role": "assistant", "content": reply, "ts": ts,
                    "is_crisis": result.get("is_crisis", False),
                })
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Mood Check-In
# ══════════════════════════════════════════════════════════════════════════════
elif page == "😊 Mood Check-In":
    st.markdown("### 😊 Mood Check-In")
    st.caption("Track and understand your emotional state. Your feelings are valid.")

    col1, col2 = st.columns([2, 1])

    with col1:
        mood_level = st.slider(
            "How are you feeling right now? (1 = Very Low, 10 = Excellent)",
            min_value=1, max_value=10, value=5, step=1,
        )
        label = mood_label(mood_level)
        color = mood_color(mood_level)
        st.markdown(
            f'<span class="mood-badge" style="background:{color};">{label}</span>',
            unsafe_allow_html=True,
        )

        mood_desc = st.text_area(
            "Describe how you're feeling in a few words",
            placeholder="e.g. I've been feeling very anxious lately, struggling to focus at work and not sleeping well...",
            height=120,
        )

        if st.button("🔍 Get Personalized Assessment", use_container_width=True):
            if mood_desc.strip():
                with st.spinner("Generating your mood assessment..."):
                    result = api_post("/api/mood-check", {"description": mood_desc, "level": mood_level})

                if "assessment" in result:
                    st.markdown("#### 💜 Your Mood Assessment")
                    st.markdown(f'<div class="resource-box">{result["assessment"]}</div>', unsafe_allow_html=True)
                    st.session_state.mood_log.append({
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "level": mood_level,
                        "label": label,
                    })
                else:
                    st.error(result.get("error", "Unable to get assessment."))
            else:
                st.warning("Please describe how you're feeling.")

    with col2:
        st.markdown("#### 📊 Mood History")
        if st.session_state.mood_log:
            for entry in reversed(st.session_state.mood_log[-8:]):
                color = mood_color(entry["level"])
                st.markdown(
                    f"<div style='padding:0.5rem;margin-bottom:0.4rem;border-radius:8px;"
                    f"border-left:4px solid {color};background:white;font-size:0.85rem;'>"
                    f"<strong>{entry['label']}</strong> ({entry['level']}/10)<br>"
                    f"<span style='color:#aaa;font-size:0.75rem;'>{entry['time']}</span></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Your mood history will appear here after check-ins.")

        st.divider()
        st.markdown("#### 🌟 Daily Affirmation")
        affirmations = [
            "You are worthy of love and healing. 💜",
            "It's okay to not be okay. Tomorrow is a new chance. 🌅",
            "Your feelings are valid. You matter. 🌟",
            "One step at a time. You are stronger than you know. 💪",
            "Reaching out is a sign of strength, not weakness. 🤝",
            "Every storm runs out of rain. Keep going. ☀️",
        ]
        import random
        aff = affirmations[datetime.now().day % len(affirmations)]
        st.markdown(
            f"<div style='background:linear-gradient(135deg,#667eea,#764ba2);"
            f"color:white;padding:1rem;border-radius:12px;font-size:0.9rem;"
            f"line-height:1.5;'>{aff}</div>",
            unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Mental Health Resources
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📚 Mental Health Resources":
    st.markdown("### 📚 Mental Health Resources")
    st.caption("Evidence-based information on mental health topics.")

    topics = [
        "Depression", "Anxiety Disorders", "Post-Traumatic Stress Disorder (PTSD)",
        "Bipolar Disorder", "Schizophrenia", "Eating Disorders",
        "Substance Use & Addiction", "Grief and Loss", "Suicide Prevention",
        "Mindfulness & Meditation", "Self-Harm Awareness", "Burnout",
    ]

    col1, col2 = st.columns([2, 1])
    with col1:
        selected_topic = st.selectbox("Choose a mental health topic", topics)
        custom_topic = st.text_input(
            "Or enter a custom topic",
            placeholder="e.g. Panic attacks, Social anxiety, Trauma recovery...",
        )

        final_topic = custom_topic.strip() if custom_topic.strip() else selected_topic

        if st.button(f"📖 Learn about: {final_topic}", use_container_width=True):
            with st.spinner(f"Loading information about {final_topic}..."):
                result = api_post("/api/resources", {"topic": final_topic})

            if "resources" in result:
                st.markdown(f"#### 📋 About: {final_topic}")
                st.markdown(f'<div class="resource-box">{result["resources"]}</div>', unsafe_allow_html=True)
            else:
                st.error(result.get("error", "Unable to load resources."))

    with col2:
        st.markdown("#### 🔗 Trusted Organizations")
        orgs = [
            ("🌐 NAMI", "https://www.nami.org"),
            ("🌐 MentalHealth.gov", "https://www.mentalhealth.gov"),
            ("🌐 WHO Mental Health", "https://www.who.int/health-topics/mental-health"),
            ("🌐 SAMHSA", "https://www.samhsa.gov"),
            ("🌐 988 Lifeline", "https://988lifeline.org"),
            ("🌐 Crisis Text Line", "https://www.crisistextline.org"),
            ("🌐 IASP", "https://www.iasp.info"),
        ]
        for name, url in orgs:
            st.markdown(f"[{name}]({url})")

        st.divider()
        st.markdown("#### 📱 Helpful Apps")
        apps = [
            "**Calm** — Meditation & Sleep",
            "**Headspace** — Mindfulness",
            "**Woebot** — CBT Chatbot",
            "**Wysa** — Emotional Support",
            "**7 Cups** — Peer Support",
            "**MoodFit** — Mood Tracking",
        ]
        for a in apps:
            st.markdown(a)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Breathing Exercise
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🫁 Breathing Exercise":
    st.markdown("### 🫁 Guided Breathing & Grounding")
    st.caption("Calm your nervous system with AI-guided breathing and grounding techniques.")

    col1, col2 = st.columns([2, 1])

    with col1:
        feeling_options = [
            "anxious", "overwhelmed", "panicking", "stressed", "sad",
            "angry", "numb", "unable to sleep", "hopeless", "restless",
        ]
        feeling = st.selectbox("How are you feeling right now?", feeling_options)
        custom_feeling = st.text_input("Or describe your feeling:", placeholder="e.g. heart racing, mind won't stop...")

        final_feeling = custom_feeling.strip() if custom_feeling.strip() else feeling

        if st.button("🫁 Generate My Breathing Exercise", use_container_width=True):
            with st.spinner("Preparing your personalized exercise..."):
                result = api_post("/api/breathing", {"feeling": final_feeling})

            if "exercise" in result:
                st.markdown("#### 🌬️ Your Personalized Exercise")
                st.markdown(f'<div class="resource-box">{result["exercise"]}</div>', unsafe_allow_html=True)
            else:
                st.error(result.get("error", "Unable to generate exercise."))

    with col2:
        st.markdown("#### ⏱️ Quick Techniques")

        st.markdown("""
        <div class="feature-card" style="margin-bottom:1rem;">
        <h3>📦 Box Breathing</h3>
        <p>Inhale 4s → Hold 4s → Exhale 4s → Hold 4s. Repeat 4×.</p>
        </div>""", unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card" style="margin-bottom:1rem;">
        <h3>4-7-8 Breathing</h3>
        <p>Inhale 4s → Hold 7s → Exhale 8s. Repeat 3-4×.</p>
        </div>""", unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card" style="margin-bottom:1rem;">
        <h3>🖐 5-4-3-2-1 Grounding</h3>
        <p>Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste.</p>
        </div>""", unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
        <h3>💪 Progressive Muscle Relaxation</h3>
        <p>Tense each muscle group for 5s, then release. Start from toes and work up.</p>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Crisis Resources
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🆘 Crisis Resources":
    st.markdown("### 🆘 Crisis Resources & Support")

    st.markdown("""
    <div class="crisis-banner">
    🆘 If you are in immediate danger, please call <strong>911</strong> (US) or your local emergency number right now.
    </div>""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card" style="text-align:center;border-top:4px solid #ef4444;">
        <h3 style="color:#ef4444;">📞 988 Lifeline</h3>
        <p style="font-size:1.6rem;font-weight:700;color:#ef4444;">Call or Text 988</p>
        <p>Free, confidential 24/7 crisis support in the United States.</p>
        <p><a href="https://988lifeline.org" target="_blank">988lifeline.org</a></p>
        </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card" style="text-align:center;border-top:4px solid #3b82f6;">
        <h3 style="color:#3b82f6;">📱 Crisis Text Line</h3>
        <p style="font-size:1.3rem;font-weight:700;color:#3b82f6;">Text HOME to 741741</p>
        <p>Free 24/7 text-based crisis support. Available in US, Canada, UK & Ireland.</p>
        <p><a href="https://www.crisistextline.org" target="_blank">crisistextline.org</a></p>
        </div>""", unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card" style="text-align:center;border-top:4px solid #8b5cf6;">
        <h3 style="color:#8b5cf6;">🌍 International</h3>
        <p style="font-size:1.1rem;font-weight:700;color:#8b5cf6;">IASP Crisis Centres</p>
        <p>Find crisis centers worldwide through the International Association for Suicide Prevention.</p>
        <p><a href="https://www.iasp.info/resources/Crisis_Centres/" target="_blank">iasp.info</a></p>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col4, col5 = st.columns(2)

    with col4:
        st.markdown("#### 🌍 International Crisis Lines")
        intl_lines = {
            "🇺🇸 USA":          "988 (Lifeline) / 1-800-273-8255",
            "🇬🇧 UK":           "116 123 (Samaritans)",
            "🇨🇦 Canada":       "1-833-456-4566",
            "🇦🇺 Australia":    "13 11 14 (Lifeline)",
            "🇮🇳 India":        "iCall: 9152987821",
            "🇩🇪 Germany":      "0800 111 0 111",
            "🇫🇷 France":       "3114",
            "🇯🇵 Japan":        "03-5774-0992",
            "🇧🇷 Brazil":       "188 (CVV)",
            "🇿🇦 South Africa": "0800 567 567",
        }
        for country, line in intl_lines.items():
            st.markdown(f"**{country}:** {line}")

    with col5:
        st.markdown("#### 🤝 How to Help Someone in Crisis")
        st.markdown("""
        1. **Stay calm** — your composure helps them feel safe
        2. **Listen without judgment** — don't minimize their pain
        3. **Ask directly** — "Are you thinking about suicide?" (it doesn't plant the idea)
        4. **Don't leave them alone** if you believe they're in danger
        5. **Remove access** to lethal means if possible
        6. **Encourage professional help** — offer to help find a therapist
        7. **Follow up** — check in after the crisis passes
        8. **Take care of yourself** — supporting someone in crisis is emotionally demanding
        """)

    st.divider()
    st.markdown("#### ⚠️ Warning Signs of Suicide Risk")
    warn_col1, warn_col2, warn_col3 = st.columns(3)
    signs_1 = ["Talking about wanting to die", "Expressing hopelessness", "Withdrawing from friends/family", "Giving away possessions"]
    signs_2 = ["Increased substance use", "Extreme mood swings", "Sleeping too much or too little", "Reckless behavior"]
    signs_3 = ["Saying goodbye to loved ones", "Searching for means online", "Sudden calmness after depression", "Unbearable pain"]
    for col, signs in [(warn_col1, signs_1), (warn_col2, signs_2), (warn_col3, signs_3)]:
        with col:
            for sign in signs:
                st.markdown(f"⚠️ {sign}")


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2rem 0 1rem;color:#9ca3af;font-size:0.78rem;border-top:1px solid #e5e7eb;margin-top:2rem;">
  <strong>MindCare AI</strong> — Powered by IBM WatsonX Granite | Problem Statement No.2: Agentic AI for Mental Health Awareness & Suicide Prevention<br>
  ⚠️ <em>This AI is not a substitute for professional mental health care. If you are in crisis, please call 988 or your local emergency number.</em><br><br>
  Made with ❤️ using IBM WatsonX AI
</div>
""", unsafe_allow_html=True)
