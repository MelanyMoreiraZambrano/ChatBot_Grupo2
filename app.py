"""
SERVIDOR FLASK - CHATBOT WWI CON INTERFAZ WEB
Conecta el chatbot NLTK con una interfaz web moderna
"""

from flask import Flask, render_template, request, jsonify
from main import ChatbotNLTK

# =======================================
# CREAR APLICACIÓN FLASK
# =======================================
app = Flask(__name__)

# Crear instancia del chatbot al iniciar
chatbot = ChatbotNLTK()

# =======================================
# RUTAS DEL SERVIDOR
# =======================================

@app.route('/')
def home():
    """
    RUTA PRINCIPAL
    Retorna la página HTML del chat
    """
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """
    RUTA PARA PROCESAR MENSAJES DEL USUARIO
    
    Recibe: JSON con mensaje del usuario
    Retorna: JSON con respuesta del chatbot
    """
    # Obtener mensaje del usuario desde la solicitud JSON
    user_message = request.json.get('message', '').strip()
    
    # Validar que no esté vacío
    if not user_message:
        return jsonify({'error': 'Mensaje vacío'}), 400
    
    # Procesar con chatbot
    bot_response = chatbot.respond(user_message)
    
    # Si no hay respuesta, enviar mensaje por defecto
    if not bot_response:
        bot_response = f"No encontré información sobre '{user_message}'"
    
    # Retornar respuesta como JSON
    return jsonify({
        'user_message': user_message,
        'bot_response': bot_response
    })


@app.route('/battle/<name>')
def get_battle(name):
    """
    RUTA PARA OBTENER INFORMACIÓN DE UNA BATALLA ESPECÍFICA
    
    Parámetro: nombre de la batalla
    Retorna: información de la batalla
    """
    result = chatbot.search_battle(name)
    
    if result:
        return jsonify({'battle_info': result})
    else:
        return jsonify({'error': 'Batalla no encontrada'}), 404


# =======================================
# EJECUTAR SERVIDOR
# =======================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("SERVIDOR FLASK - CHATBOT WWI")
    print("="*70)
    print("\nAbre tu navegador en: http://localhost:5000")
    print("Presiona Ctrl+C para detener el servidor\n")
    print("="*70 + "\n")
    
    # Ejecutar servidor en puerto 5000
    # debug=True permite recargar automáticamente al cambiar código
    app.run(debug=True, port=5000)
