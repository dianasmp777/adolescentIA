import os
from flask import Flask, render_template, request, jsonify, session
from groq import Groq
from dotenv import load_dotenv

app = Flask(__name__)
app.secret_key = "clave_secreta"

def cargar_api_key():
    load_dotenv()
    return os.environ.get("GROQ_API_KEY")

def cliente():
    return Groq(api_key=cargar_api_key())

def prompt():
    return """
Eres adolescentIA 😎.

Tu misión es explicar jerga adolescente:
- significado
- ejemplo
- traducción formal
- tono claro en español
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    mensaje = data.get("mensaje")

    if "historial" not in session:
        session["historial"] = [{"role": "system", "content": prompt()}]

    historial = session["historial"]

    historial.append({"role": "user", "content": mensaje})

    c = cliente()

    response = c.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=historial,
        temperature=0.5
    )

    respuesta = response.choices[0].message.content

    historial.append({"role": "assistant", "content": respuesta})
    session["historial"] = historial

    return jsonify({"respuesta": respuesta})

@app.route("/reset", methods=["POST"])
def reset():
    session.pop("historial", None)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True)