import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
from datetime import datetime

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), "config.env"))

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "mental_health_agent_secret_2024")
CORS(app)

# WatsonX configuration
WATSONX_API_KEY    = os.getenv("WATSONX_API_KEY")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "c5a69110-013a-4d0b-9bf8-d64bd0a69b81")
WATSONX_URL        = os.getenv("WATSONX_URL",        "https://us-south.ml.cloud.ibm.com")


def get_model(max_tokens=900):
    """Return a configured WatsonX ModelInference instance."""
    credentials = Credentials(url=WATSONX_URL, api_key=WATSONX_API_KEY)
    return ModelInference(
        model_id="ibm/granite-13b-chat-v2",
        credentials=credentials,
        project_id=WATSONX_PROJECT_ID,
        params={
            GenParams.DECODING_METHOD:    "greedy",
            GenParams.MAX_NEW_TOKENS:     max_tokens,
            GenParams.MIN_NEW_TOKENS:     40,
            GenParams.REPETITION_PENALTY: 1.1,
            GenParams.STOP_SEQUENCES:     ["Human:", "User:"],
        },
    )


# ── Prompts ───────────────────────────────────────────────────────────────────

CHAT_PROMPT = """\
You are MindCare, a compassionate and professional AI mental health support assistant \
dedicated to mental health awareness and suicide prevention. Your role is to:
- Provide empathetic, non-judgmental emotional support
- Offer evidence-based coping strategies and mental health resources
- Recognize signs of crisis and always provide crisis hotline numbers when needed
- Promote mental wellness, resilience, and self-care practices
- Educate users about mental health conditions with sensitivity
- Encourage professional help when appropriate
- Use active listening techniques and validate feelings

CRITICAL SAFETY RULE: If a user expresses suicidal thoughts, self-harm intent, or is in crisis,
ALWAYS immediately provide:
  National Suicide Prevention Lifeline: 988 (call or text, US)
  Crisis Text Line: Text HOME to 741741
  International resources: https://www.iasp.info/resources/Crisis_Centres/
  Emergency services: 911 if in immediate danger.
Never dismiss or minimize these expressions. Always take them seriously.

Be warm, supportive, and professional. Use clear, accessible language. Never diagnose.
Always remind users you are an AI and encourage professional consultation for clinical concerns.

User: {user_message}
MindCare:"""

MOOD_ASSESSMENT_PROMPT = """\
You are a compassionate mental health AI. A user has described their current emotional state.
Provide a brief, empathetic mood assessment and 3-5 personalized coping strategies.

User's description: {mood_description}
Mood level (1=very low, 10=very high): {mood_level}

Provide:
1. Empathetic acknowledgment of their feelings (2-3 sentences)
2. Brief insight into what they might be experiencing
3. 3-5 specific, actionable coping strategies tailored to their mood
4. One affirmation or encouraging message
5. When to seek professional help (if applicable)

Format clearly with sections. Be warm and supportive.
MindCare:"""

CRISIS_ASSESSMENT_PROMPT = """\
You are a crisis intervention AI assistant trained in mental health first aid.
A user may be experiencing a mental health crisis.

User message: {message}

Respond with:
1. Immediate empathetic acknowledgment
2. Safety check - gently ask if they are safe right now
3. Crisis resources (ALWAYS include all of these):
   - National Suicide Prevention Lifeline: 988 (US)
   - Crisis Text Line: Text HOME to 741741
   - Emergency Services: 911
   - International resources: https://www.iasp.info/resources/Crisis_Centres/
4. Grounding technique for immediate relief (5-4-3-2-1 technique)
5. Next steps to reach professional support

Keep the response compassionate, calm, and focused on immediate safety.
MindCare:"""

RESOURCE_PROMPT = """\
You are a mental health resource specialist. Provide comprehensive information about:
Topic: {topic}

Include:
1. Clear explanation of the topic (what it is, signs and symptoms)
2. How it affects individuals and communities
3. Evidence-based treatment options and therapies
4. Self-help strategies and coping techniques
5. How to support someone experiencing this
6. Recommended resources, books, apps, and websites
7. When and how to seek professional help
8. Myths vs. facts (dispel common misconceptions)

Use clear, compassionate, non-stigmatizing language. Format with headers.
MindCare:"""

BREATHING_EXERCISE_PROMPT = """\
You are a mindfulness and relaxation expert. Create a personalized guided breathing \
and grounding exercise for someone who is feeling: {feeling}

Include:
1. Brief explanation of why this technique helps
2. Step-by-step 4-7-8 breathing or box breathing instructions
3. A 5-4-3-2-1 grounding exercise
4. A short body scan relaxation
5. A calming affirmation to end with

Make it gentle, calming, and easy to follow. Write in a soothing, present-tense voice.
MindCare:"""


# ── Crisis keywords detection ─────────────────────────────────────────────────

CRISIS_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "want to die",
    "don't want to live", "self-harm", "hurt myself", "cutting", "overdose",
    "no reason to live", "better off dead", "can't go on", "give up on life",
    "end it all", "not worth living", "take my life",
]

def is_crisis_message(text: str) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in CRISIS_KEYWORDS)


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Message cannot be empty"}), 400

    crisis = is_crisis_message(user_message)
    prompt = CRISIS_ASSESSMENT_PROMPT.format(message=user_message) if crisis \
             else CHAT_PROMPT.format(user_message=user_message)

    try:
        model = get_model(max_tokens=1000)
        response = model.generate_text(prompt=prompt)
        reply = response.strip() if response else \
            "I'm here for you. Please know you are not alone. If you need immediate help, call 988."
        return jsonify({
            "reply": reply,
            "is_crisis": crisis,
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
        })
    except Exception as exc:
        return jsonify({
            "reply": (
                "I'm experiencing a technical issue, but I'm still here for you. "
                "If you need immediate support, please call 988 (Suicide & Crisis Lifeline) "
                "or text HOME to 741741."
            ),
            "is_crisis": crisis,
            "status": "error",
            "error_detail": str(exc),
        }), 500


@app.route("/api/mood-check", methods=["POST"])
def mood_check():
    data = request.get_json(silent=True) or {}
    mood_description = data.get("description", "").strip()
    mood_level = data.get("level", 5)

    if not mood_description:
        return jsonify({"error": "Mood description cannot be empty"}), 400

    try:
        model = get_model(max_tokens=800)
        response = model.generate_text(
            prompt=MOOD_ASSESSMENT_PROMPT.format(
                mood_description=mood_description,
                mood_level=mood_level,
            )
        )
        return jsonify({"assessment": response.strip(), "status": "success"})
    except Exception as exc:
        return jsonify({"assessment": f"Error: {exc}", "status": "error"}), 500


@app.route("/api/resources", methods=["POST"])
def resources():
    data = request.get_json(silent=True) or {}
    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Topic cannot be empty"}), 400

    try:
        model = get_model(max_tokens=900)
        response = model.generate_text(prompt=RESOURCE_PROMPT.format(topic=topic))
        return jsonify({"resources": response.strip(), "status": "success"})
    except Exception as exc:
        return jsonify({"resources": f"Error: {exc}", "status": "error"}), 500


@app.route("/api/breathing", methods=["POST"])
def breathing_exercise():
    data = request.get_json(silent=True) or {}
    feeling = data.get("feeling", "anxious").strip()

    try:
        model = get_model(max_tokens=700)
        response = model.generate_text(
            prompt=BREATHING_EXERCISE_PROMPT.format(feeling=feeling)
        )
        return jsonify({"exercise": response.strip(), "status": "success"})
    except Exception as exc:
        return jsonify({"exercise": f"Error: {exc}", "status": "error"}), 500


@app.route("/api/crisis-resources")
def crisis_resources():
    """Always-available static crisis resources endpoint."""
    return jsonify({
        "status": "ok",
        "resources": {
            "us_lifeline": {
                "name": "National Suicide Prevention Lifeline",
                "phone": "988",
                "text": "Text HOME to 741741",
                "web": "https://988lifeline.org",
            },
            "crisis_text": {
                "name": "Crisis Text Line",
                "text": "Text HOME to 741741",
                "web": "https://www.crisistextline.org",
            },
            "international": {
                "name": "IASP Crisis Centres",
                "web": "https://www.iasp.info/resources/Crisis_Centres/",
            },
            "emergency": "911 (US) / 112 (EU) / 999 (UK)",
        },
        "message": "If you or someone you know is in immediate danger, please call emergency services.",
    })


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "Mental Health Agent API", "version": "1.0.0"})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
