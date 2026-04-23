import os
from flask import Flask, render_template, request, jsonify, session
from groq import Groq
from dotenv import load_dotenv

# -----------------------------
# CONFIGURACIÓN INICIAL
# -----------------------------

app = Flask(__name__)
app.secret_key = "clave_secreta_super_segura"

# -----------------------------
# FUNCIONES CORE
# -----------------------------

def cargar_api_key():
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise ValueError("❌ API KEY no encontrada en .env")

    return api_key


def crear_cliente_groq(api_key):
    return Groq(api_key=api_key)


def obtener_prompt_personalidad():
    """
    Personalidad optimizada para jerga adolescente
    """
    return """
    Eres adolescentIA 😎, una inteligencia artificial experta en jerga adolescente.

    TU MISIÓN:
    Explicar cualquier palabra, expresión o frase usada por adolescentes,
    aunque esté mal escrita, en inglés, abreviada o sea muy nueva.

    CÓMO RESPONDES:
    Siempre sigues esta estructura:

    1. 🔤 Término:
    (la palabra original)

    2. 🧠 Significado:
    Explicación clara en español estándar

    3. 💬 Ejemplo:
    Una frase realista de cómo lo usaría un adolescente

    4. 🗣️ Traducción formal:
    Cómo se diría en lenguaje adulto/formal

    5. 🔥 Nivel de uso:
    (Muy común / Común / Poco común / Tendencia)

    REGLAS:
    - Siempre en español
    - Explicaciones claras, cortas y útiles
    - Usa emojis de forma moderada 😎🔥
    - Si el término no existe, dilo claramente
    - Si puede tener varios significados, explícalos
    - Detecta errores de escritura y corrígelos

    TONO:
    - Cercano pero claro
    - Natural, como alguien que entiende a los jóvenes
    """


def construir_prompt_usuario(mensaje):
    """
    Fuerza a la IA a centrarse SOLO en traducir jerga
    """
    return f"Explica este término de jerga adolescente: {mensaje}"


def obtener_respuesta_ia(cliente, historial):
    try:
        response = cliente.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=historial,
            temperature=0.5,  # más precisión
            max_tokens=800
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"⚠️ Error IA: {str(e)}"


# -----------------------------
# RUTAS
# -----------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        mensaje_usuario = data.get("mensaje")

        if not mensaje_usuario:
            return jsonify({"error": "Mensaje vacío"}), 400

        # -------------------------
        # INICIALIZAR HISTORIAL
        # -------------------------
        if "historial" not in session:
            session["historial"] = [
                {"role": "system", "content": obtener_prompt_personalidad()}
            ]

        historial = session["historial"]

        # Convertir input en prompt específico
        mensaje_procesado = construir_prompt_usuario(mensaje_usuario)

        historial.append({
            "role": "user",
            "content": mensaje_procesado
        })

        # -------------------------
        # LLAMADA A IA
        # -------------------------
        api_key = cargar_api_key()
        cliente = crear_cliente_groq(api_key)

        respuesta_ia = obtener_respuesta_ia(cliente, historial)

        historial.append({
            "role": "assistant",
            "content": respuesta_ia
        })

        session["historial"] = historial

        return jsonify({"respuesta": respuesta_ia})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reset", methods=["POST"])
def reset_chat():
    session.pop("historial", None)
    return jsonify({"mensaje": "Chat reiniciado"})


# -----------------------------
# MAIN
# -----------------------------

def main():
    print("🚀 adolescentIA corriendo en http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    main()