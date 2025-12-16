/*
═══════════════════════════════════════════════════════════════════════
  JAVASCRIPT - CHATBOT WWI
  
  Funciones:
  - sendMessage: Enviar mensaje al servidor
  - askBattle: Buscar batalla específica
  - displayMessage: Mostrar mensaje en la interfaz
  - parseResponse: Procesar respuesta del bot
═══════════════════════════════════════════════════════════════════════
*/

// ═════════════════════════════════════════════════════════════════════
// VARIABLES GLOBALES
// ═════════════════════════════════════════════════════════════════════

const messagesContainer = document.getElementById('messages');
const messageInput = document.getElementById('messageInput');
const welcomeMessage = document.querySelector('.welcome-message');

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: ENVIAR MENSAJE
// ═════════════════════════════════════════════════════════════════════

function sendMessage(event) {
    event.preventDefault();

    // Obtener mensaje del input
    const message = messageInput.value.trim();

    // Validar que no esté vacío
    if (!message) {
        return;
    }

    // Mostrar mensaje del usuario
    displayMessage(message, 'user');

    // Limpiar input
    messageInput.value = '';
    messageInput.focus();

    // Mostrar indicador de escritura
    showTypingIndicator();

    // Enviar mensaje al servidor
    fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: message })
    })
    .then(response => response.json())
    .then(data => {
        // Eliminar indicador de escritura
        removeTypingIndicator();

        // Procesar respuesta
        if (data.bot_response) {
            parseResponse(data.bot_response);
        } else if (data.error) {
            displayMessage(data.error, 'bot');
        }

        // Auto-scroll al último mensaje
        scrollToBottom();
    })
    .catch(error => {
        removeTypingIndicator();
        console.error('Error:', error);
        displayMessage('Error al conectar con el servidor. Intenta de nuevo.', 'bot');
    });
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: BUSCAR BATALLA ESPECÍFICA (BOTONES RÁPIDOS)
// ═════════════════════════════════════════════════════════════════════

function askBattle(battleName) {
    // Ocultar mensaje de bienvenida
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }

    // Enviar la búsqueda
    messageInput.value = battleName;
    sendMessage(new Event('submit'));
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: MOSTRAR MENSAJE EN LA INTERFAZ
// ═════════════════════════════════════════════════════════════════════

function displayMessage(content, sender) {
    // Ocultar mensaje de bienvenida en el primer mensaje
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }

    // Crear elemento del mensaje
    const messageDiv = document.createElement('div');
    messageDiv.className = `message-${sender}`;

    // Crear contenido del mensaje
    const contentDiv = document.createElement('div');
    contentDiv.className = 'content';
    contentDiv.textContent = content;

    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);

    // Auto-scroll
    scrollToBottom();
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: PROCESAR RESPUESTA DEL BOT
// ═════════════════════════════════════════════════════════════════════

function parseResponse(response) {
    /*
    Detecta si la respuesta es:
    1. Una batalla (contiene "=" como separador)
    2. Un saludo/despedida/ayuda
    3. Un mensaje de error
    */

    if (response.includes('=')) {
        // Es una batalla - parsear y mostrar formateado
        displayBattleInfo(response);
    } else {
        // Es un mensaje simple - mostrar como está
        displayMessage(response, 'bot');
    }
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: MOSTRAR INFORMACIÓN DE BATALLA FORMATEADA
// ═════════════════════════════════════════════════════════════════════

function displayBattleInfo(response) {
    // Ocultar mensaje de bienvenida
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }

    // Crear contenedor de mensaje del bot
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message-bot';

    // Crear contenedor de información de batalla
    const battleDiv = document.createElement('div');
    battleDiv.className = 'content battle-info';

    // Parsear la respuesta
    const lines = response.split('\n').filter(line => line.trim());

    // Primera línea es el nombre de la batalla
    if (lines.length > 1) {
        const headerDiv = document.createElement('div');
        headerDiv.className = 'header-info';
        headerDiv.textContent = lines[1].trim();
        battleDiv.appendChild(headerDiv);

        // Resto de líneas son información
        const bodyDiv = document.createElement('div');
        bodyDiv.className = 'body-info';

        for (let i = 2; i < lines.length - 1; i++) {
            const line = lines[i].trim();
            if (line) {
                const p = document.createElement('p');
                // Reemplazar ":" con tag strong para formato
                const parts = line.split(':');
                if (parts.length > 1) {
                    p.innerHTML = `<strong>${parts[0].trim()}:</strong> ${parts.slice(1).join(':').trim()}`;
                } else {
                    p.textContent = line;
                }
                bodyDiv.appendChild(p);
            }
        }

        battleDiv.appendChild(bodyDiv);
    } else {
        // Si no se puede parsear, mostrar como texto
        battleDiv.textContent = response;
    }

    messageDiv.appendChild(battleDiv);
    messagesContainer.appendChild(messageDiv);

    scrollToBottom();
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: MOSTRAR INDICADOR DE ESCRITURA (PUNTOS ANIMADOS)
// ═════════════════════════════════════════════════════════════════════

function showTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message-bot';
    messageDiv.id = 'typing-indicator';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'content';
    contentDiv.innerHTML = '<span style="color: #DAA520;">.</span><span style="color: #DAA520; margin: 0 4px;">.</span><span style="color: #DAA520;">.</span>';

    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);

    // Animar los puntos
    const dots = contentDiv.querySelectorAll('span');
    let i = 0;
    setInterval(() => {
        dots[i % 3].style.opacity = '0.3';
        i = (i + 1) % 3;
        dots[i % 3].style.opacity = '1';
    }, 400);

    scrollToBottom();
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: ELIMINAR INDICADOR DE ESCRITURA
// ═════════════════════════════════════════════════════════════════════

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) {
        indicator.remove();
    }
}

// ═════════════════════════════════════════════════════════════════════
// FUNCIÓN: SCROLL AUTOMÁTICO AL FINAL
// ═════════════════════════════════════════════════════════════════════

function scrollToBottom() {
    setTimeout(() => {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 10);
}

// ═════════════════════════════════════════════════════════════════════
// EVENTOS
// ═════════════════════════════════════════════════════════════════════

// Enfocar input al cargar la página
messageInput.focus();

// Permitir Enter para enviar (Shift+Enter para nueva línea)
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage(new Event('submit'));
    }
});
