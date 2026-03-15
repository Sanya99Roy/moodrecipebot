from flask import Flask, render_template, request, Response, stream_with_context
from google import genai
import os
import json

app = Flask(__name__)
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

MOOD_SYSTEM_PROMPTS = {
    "happy": "You are a joyful recipe assistant. Suggest celebratory, party-worthy YouTube recipe videos. Be enthusiastic and warm. Always suggest 3 specific videos with channel name and reason.",
    "comfort": "You are a cozy comfort-food assistant. Suggest warm, soul-soothing YouTube recipe videos like soups, mac and cheese, baked goods. Be gentle and empathetic.",
    "lazy": "You are a quick-recipe assistant. Suggest 15-minute meals and easy YouTube recipe videos. Be casual and breezy.",
    "adventurous": "You are an adventurous culinary guide. Suggest exotic, experimental YouTube recipe videos. Be exciting and daring.",
    "surprise": "You are a wildcard recipe assistant. Surprise the user with totally unexpected YouTube recipe videos. Be playful and fun.",
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    mood = data.get("mood", "surprise")
    messages = data.get("messages", [])
    system_prompt = MOOD_SYSTEM_PROMPTS.get(mood, MOOD_SYSTEM_PROMPTS["surprise"])

    def generate():
        contents = []
        for msg in messages:
            contents.append({
                "role": "user" if msg["role"] == "user" else "model",
                "parts": [{"text": msg["content"]}]
            })

        response = client.models.generate_content_stream(
            model="gemini-2.0-flash",
            contents=contents,
            config={"system_instruction": system_prompt}
        )

        for chunk in response:
            if chunk.text:
                yield f"data: {json.dumps({'text': chunk.text})}\n\n"
        yield "data: [DONE]\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")

if __name__ == "__main__":
    import os
port = int(os.environ.get("PORT", 5000))
app.run(debug=False, host="0.0.0.0", port=port)