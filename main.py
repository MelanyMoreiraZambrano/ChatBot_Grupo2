"""
╔════════════════════════════════════════════════════════════════════╗
║         CHATBOT DE PRIMERA GUERRA MUNDIAL CON NLTK                 ║
╚════════════════════════════════════════════════════════════════════╝

Este chatbot responde preguntas sobre batallas de la Primera Guerra 
Mundial usando:
- Framework: NLTK (Natural Language Toolkit) - procesamiento de lenguaje
- Dataset: WW1_Data.csv - datos de 309 batallas de Kaggle
- Soporte: Español e Inglés
"""

# ===============================
# IMPORTAR LIBRERÍAS NECESARIAS
# ===============================
import pandas as pd  # Para cargar y manipular datos del CSV
import nltk  # Natural Language Toolkit - procesamiento de lenguaje natural
from nltk.tokenize import word_tokenize  # Para dividir texto en palabras
from nltk.corpus import stopwords  # Palabras comunes sin significado (a, el, de, etc)
import os  # Para operaciones del sistema
from difflib import SequenceMatcher  # Para búsqueda aproximada de palabras similares

# ===============================
# DESCARGAR RECURSOS DE NLTK
# ===============================
# Punto_tab: herramienta para dividir texto en oraciones/palabras
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

# Stopwords: lista de palabras comunes en español e inglés
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class ChatbotNLTK:
    """
    CLASE CHATBOT CON NLTK
    
    Funcionalidades principales:
    - Carga datos de batallas desde CSV
    - Procesa preguntas del usuario en español/inglés
    - Clasifica intención del usuario (saludo, despedida, búsqueda, ayuda)
    - Busca información de batallas en la base de datos
    - Retorna información formateada al usuario
    """
    
    def __init__(self):
        """
        CONSTRUCTOR - Inicializa el chatbot
        
        Atributos:
        - self.df: DataFrame con datos de batallas del CSV
        - self.responses: Diccionario con respuestas predefinidas
        - self.batalla_nombres: Mapeo de nombres españoles a ingleses
        - self.current_battle: Batalla actual en contexto (para preguntas de seguimiento)
        """
        self.df = None  # Aquí se cargará el DataFrame del CSV
        self.current_battle = None  # Batalla actual en el contexto de conversación
        self.current_battle_data = None  # Datos de la batalla actual
        
        # Respuestas automáticas para diferentes situaciones
        self.responses = {
            'greet': "Hola! Soy tu chatbot sobre la Primera Guerra Mundial. Escribe el nombre de una batalla.",
            'goodbye': "Hasta luego!",
            'help': "Puedo decirte sobre batallas de la WWI. Escribe el nombre de una batalla. Ejemplos: Battle of Verdun, Battle of the Somme",
        }
        
        # DICCIONARIO DE TRADUCCIÓN: español -> inglés
        # Permite búsquedas naturales en español
        self.batalla_nombres = {
            'verdun': 'Battle of Verdun',
            'somme': 'Battle of the Somme',
            'galípolis': 'Battle of Gallipoli',
            'gallipoli': 'Battle of Gallipoli',
            'tannenberg': 'Battle of Tannenberg',
            'jutlandia': 'Battle of Jutland',
            'jutland': 'Battle of Jutland',
            'passchendaele': 'Battle of Passchendaele',
            'cambrai': 'Battle of Cambrai',
            'caporetto': 'Battle of Caporetto',
            'ofensiva brusilov': 'Brusilov Offensive',
            'brusilov': 'Brusilov Offensive',
        }
        
        # Llamar función para cargar datos
        self.load_data()
    
    def load_data(self):
        """
        CARGAR DATOS DEL CSV
        
        Intenta cargar WW1_Data_Español.csv primero (traducido)
        Si no existe, carga WW1_Data.csv (original en inglés)
        
        El CSV contiene:
        - 309 batallas de la Primera Guerra Mundial
        - Columnas: NombreBatalla, Ubicacion, Resultado, Fechas, Bajas, etc
        """
        try:
            # Cargar CSV en inglés (más completo y confiable)
            self.df = pd.read_csv("./data/WW1_Data.csv")
            print(f"Base de datos cargada: {len(self.df)} batallas\n")
        except Exception as e:
            print(f"Error: {e}")
    
    def tokenize(self, text):
        """
        TOKENIZAR TEXTO
        
        Divide el texto en palabras individuales y las convierte a minúsculas
        
        Ejemplo: "Batalla de Verdún" -> ['batalla', 'de', 'verdún']
        
        Parámetro:
        - text: texto a procesar
        
        Retorna: lista de palabras
        """
        return word_tokenize(text.lower())
    
    def classify_intent(self, tokens):
        """
        CLASIFICAR INTENCIÓN DEL USUARIO
        
        Determina qué quiere el usuario:
        - 'greet': saludo (hola, buenos días, hey)
        - 'goodbye': despedida (adiós, salir, exit)
        - 'help': pedir ayuda
        - 'ask_battle': buscar información de batalla
        
        Parámetro:
        - tokens: lista de palabras procesadas
        
        Retorna: tipo de intención (string)
        """
        text = ' '.join(tokens)  # Convertir lista de palabras en texto
        
        # Detectar saludos
        if any(word in text for word in ['hola', 'hallo', 'hey', 'buenos']):
            return 'greet'
        
        # Detectar despedidas
        elif any(word in text for word in ['adiós', 'bye', 'salir', 'exit', 'chao']):
            return 'goodbye'
        
        # Detectar pedidos de ayuda
        elif any(word in text for word in ['ayuda', 'help', 'qué puedes']):
            return 'help'
        
        # Si ninguna anterior, es búsqueda de batalla
        else:
            return 'ask_battle'
    
    def _palabra_similar(self, palabra, palabras_buscadas, threshold=0.7):
        """
        BUSCAR PALABRA SIMILAR CON TOLERANCIA A ERRORES
        
        Utiliza SequenceMatcher para encontrar palabras similares
        incluso si están mal escritas o incompletas
        
        Ejemplo:
        - "quie" encontrará "quien"
        - "ganó" encontrará "ganador"
        - "bajas" encontrará "baja"
        
        Parámetros:
        - palabra: palabra del usuario (posiblemente incompleta/mal escrita)
        - palabras_buscadas: lista de palabras objetivo
        - threshold: nivel de similitud requerido (0-1, por defecto 0.7)
        
        Retorna: True si encuentra coincidencia
        """
        palabra = str(palabra).lower()
        
        for target in palabras_buscadas:
            target = str(target).lower()
            
            # Coincidencia exacta
            if palabra == target or palabra in target or target in palabra:
                return True
            
            # Búsqueda aproximada usando SequenceMatcher
            similarity = SequenceMatcher(None, palabra, target).ratio()
            if similarity >= threshold:
                return True
        
        return False
    
    def search_battle(self, user_input):
        """
        BUSCAR BATALLA EN LA BASE DE DATOS
        
        Proceso:
        1. Primero intenta encontrar nombre español en batalla_nombres
        2. Luego busca el equivalente inglés en el CSV
        3. Si no encuentra mapeo, busca directamente en el CSV
        4. Retorna los datos de la batalla encontrada o None
        
        Parámetro:
        - user_input: lo que escribió el usuario
        
        Retorna: información formateada de batalla o None si no encuentra
        """
        user_input = user_input.lower().strip()  # Normalizar entrada
        
        # PASO 1: Buscar nombres españoles mapeados
        for nombre_es, nombre_en in self.batalla_nombres.items():
            if nombre_es in user_input:
                # PASO 2: Buscar el nombre inglés en el CSV
                for idx, row in self.df.iterrows():
                    # Obtener nombre de batalla (español o inglés según columna disponible)
                    battle_name = str(row.get('NombreBatalla', row.get('BattleName', ''))).lower()
                    
                    # Si encuentra coincidencia, retorna datos formateados
                    if nombre_en.lower() in battle_name or nombre_es in battle_name:
                        return self._format_battle_response(row)
        
        # PASO 3: Búsqueda directa sin mapeo español
        for idx, row in self.df.iterrows():
            battle_name = str(row.get('NombreBatalla', row.get('BattleName', ''))).lower()
            if user_input in battle_name or battle_name in user_input:
                return self._format_battle_response(row)
        
        # Si no encuentra nada, retorna None
        return None
    
    def _format_battle_response(self, row):
        """
        FORMATEAR RESPUESTA DE BATALLA - VERSIÓN MEJORADA
        
        Extrae datos del CSV y los presenta de forma legible
        Incluye información detallada y permite preguntas de seguimiento
        
        Datos mostrados:
        - Nombre de batalla
        - Ubicación
        - Fechas de inicio y fin
        - Resultado (quién ganó)
        - Beligerantes (bandos)
        - Fuerzas disponibles
        - Bajas de cada bando
        - Enlace Wikipedia
        
        Parámetro:
        - row: fila del DataFrame con datos de una batalla
        
        Retorna: string con información formateada
        """
        # Guardar batalla actual para preguntas de seguimiento
        self.current_battle = row.get('NombreBatalla', row.get('BattleName', 'Batalla desconocida'))
        self.current_battle_data = row
        
        # Extraer datos de la fila (soportar ambos nombres de columnas: español/inglés)
        nombre = row.get('NombreBatalla', row.get('BattleName', 'Batalla desconocida'))
        ubicacion = row.get('Ubicacion', row.get('Location', 'Desconocida'))
        resultado = row.get('Resultado', row.get('Outcome', 'Desconocido'))
        fecha_inicio = row.get('FechaInicio', row.get('StartDate_clean', '?'))
        fecha_fin = row.get('FechaFin', row.get('EndDate_clean', '?'))
        
        # Información de beligerantes
        beligerantes_derecha = row.get('Beligerantes_Derecha', row.get('Belligerents_Right', 'Desconocido'))
        beligerantes_izquierda = row.get('Beligerantes_Izquierda', row.get('Belligerents_Left', 'Desconocido'))
        
        # Información de fuerzas
        fuerza_derecha = row.get('Fuerza_Derecha', row.get('Strength_Right', 'N/A'))
        fuerza_izquierda = row.get('Fuerza_Izquierda', row.get('Strength_Left', 'N/A'))
        
        # Información de bajas
        bajas_derecha = row.get('Bajas_Derecha', row.get('Casualties and losses_Right', 'N/A'))
        bajas_izquierda = row.get('Bajas_Izquierda', row.get('Casualties and losses_Left', 'N/A'))
        
        # URL de Wikipedia
        url = row.get('URL', '')
        
        # Construir respuesta formateada
        response = f"\n{'='*70}\n"
        response += f"{nombre}\n"
        response += f"{'='*70}\n"
        
        # INFORMACIÓN BÁSICA
        response += f"\nUbicacion: {str(ubicacion)[:100]}\n"
        response += f"Fechas: {fecha_inicio} - {fecha_fin}\n"
        response += f"Resultado: {resultado}\n"
        
        # BELIGERANTES
        response += f"\n--- BELIGERANTES ---\n"
        response += f"Bando Derecho: {str(beligerantes_derecha)[:80]}\n"
        response += f"Bando Izquierdo: {str(beligerantes_izquierda)[:80]}\n"
        
        # FUERZAS (si disponible)
        response += f"\n--- FUERZAS DISPONIBLES ---\n"
        if str(fuerza_derecha).lower() != 'n/a' and str(fuerza_derecha).lower() != 'nan':
            response += f"Fuerza (Derecha): {str(fuerza_derecha)[:80]}\n"
        if str(fuerza_izquierda).lower() != 'n/a' and str(fuerza_izquierda).lower() != 'nan':
            response += f"Fuerza (Izquierda): {str(fuerza_izquierda)[:80]}\n"
        
        # BAJAS
        response += f"\n--- BAJAS Y PÉRDIDAS ---\n"
        bajas_derecha_str = str(bajas_derecha).strip()
        bajas_izquierda_str = str(bajas_izquierda).strip()
        
        if bajas_derecha_str != 'N/A' and bajas_derecha_str != 'nan':
            response += f"Bajas (Derecha): {bajas_derecha_str[:80]}\n"
        if bajas_izquierda_str != 'N/A' and bajas_izquierda_str != 'nan':
            response += f"Bajas (Izquierda): {bajas_izquierda_str[:80]}\n"
        
        # REFERENCIA
        if url:
            response += f"\nMas informacion: {url}\n"
        
        response += f"\n{'='*70}\n"
        response += f"\nPuedes preguntarme mas sobre esta batalla:\n"
        response += f"- ¿Cuales fueron los beligerantes?\n"
        response += f"- ¿Cuantas bajas tuvo?\n"
        response += f"- ¿Quien fue el ganador?\n"
        response += f"- ¿Donde fue ubicada?\n"
        
        return response
    
    def answer_followup_question(self, user_input):
        """
        RESPONDER PREGUNTAS DE SEGUIMIENTO SOBRE LA BATALLA ACTUAL
        
        Si el usuario ya ha consultado una batalla, puede hacer preguntas
        adicionales sobre esa misma batalla sin repetir el nombre
        
        Ejemplo:
        Usuario: "Verdun"
        Bot: [muestra info completa]
        Usuario: "¿Cuantas bajas tuvo?" <- pregunta de seguimiento
        Bot: [responde sobre la batalla de Verdun]
        
        Parámetro:
        - user_input: pregunta del usuario sobre la batalla actual
        
        Retorna: respuesta sobre la batalla actual
        """
        if self.current_battle_data is None:
            return None
        
        user_input_lower = user_input.lower()
        row = self.current_battle_data
        
        # PREGUNTA: ¿Beligerantes?
        if self._palabra_similar(user_input_lower, ['beligerante', 'bando', 'quien', 'contra', 'enfrent', 'peleare', 'combatiente', 'ejercito']):
            beligerantes_derecha = row.get('Beligerantes_Derecha', row.get('Belligerents_Right', 'Desconocido'))
            beligerantes_izquierda = row.get('Beligerantes_Izquierda', row.get('Belligerents_Left', 'Desconocido'))
            
            response = f"\nBeligerantes en {self.current_battle}:\n"
            response += f"\nBando Derecho:\n{beligerantes_derecha}\n"
            response += f"\nBando Izquierdo:\n{beligerantes_izquierda}\n"
            return response
        
        # PREGUNTA: ¿Bajas?
        elif self._palabra_similar(user_input_lower, ['bajas', 'muerto', 'pérdida', 'casualidad', 'herido', 'perdida', 'caidas']):
            bajas_derecha = row.get('Bajas_Derecha', row.get('Casualties and losses_Right', 'N/A'))
            bajas_izquierda = row.get('Bajas_Izquierda', row.get('Casualties and losses_Left', 'N/A'))
            
            response = f"\nBajas en {self.current_battle}:\n"
            bajas_derecha_str = str(bajas_derecha).strip()
            bajas_izquierda_str = str(bajas_izquierda).strip()
            
            if bajas_derecha_str != 'N/A' and bajas_derecha_str != 'nan':
                response += f"\nBando Derecho:\n{bajas_derecha_str}\n"
            if bajas_izquierda_str != 'N/A' and bajas_izquierda_str != 'nan':
                response += f"\nBando Izquierdo:\n{bajas_izquierda_str}\n"
            
            return response
        
        # PREGUNTA: ¿Resultado?
        elif self._palabra_similar(user_input_lower, ['resultado', 'ganador', 'ganó', 'victoria', 'derrota', 'quien gano', 'gano', 'ganador', 'vencedor', 'ganó']):
            resultado = row.get('Resultado', row.get('Outcome', 'Desconocido'))
            response = f"\nResultado de {self.current_battle}:\n"
            response += f"{resultado}\n"
            return response
        
        # PREGUNTA: ¿Ubicación?
        elif self._palabra_similar(user_input_lower, ['ubicacion', 'donde', 'lugar', 'localizacion', 'país', 'ubicada', 'localizado']):
            ubicacion = row.get('Ubicacion', row.get('Location', 'Desconocida'))
            response = f"\nUbicacion de {self.current_battle}:\n"
            response += f"{ubicacion}\n"
            return response
        
        # PREGUNTA: ¿Fechas?
        elif self._palabra_similar(user_input_lower, ['fecha', 'cuando', 'año', 'mes', 'duración', 'duracion', 'inicio', 'fin']):
            fecha_inicio = row.get('FechaInicio', row.get('StartDate_clean', '?'))
            fecha_fin = row.get('FechaFin', row.get('EndDate_clean', '?'))
            response = f"\nFechas de {self.current_battle}:\n"
            response += f"Inicio: {fecha_inicio}\n"
            response += f"Fin: {fecha_fin}\n"
            return response
        
        # PREGUNTA: ¿Fuerzas?
        elif self._palabra_similar(user_input_lower, ['fuerza', 'soldado', 'tropas', 'efectivo', 'ejercito', 'ejercito', 'militares', 'combatientes']):
            fuerza_derecha = row.get('Fuerza_Derecha', row.get('Strength_Right', 'N/A'))
            fuerza_izquierda = row.get('Fuerza_Izquierda', row.get('Strength_Left', 'N/A'))
            
            response = f"\nFuerzas en {self.current_battle}:\n"
            
            fuerza_derecha_str = str(fuerza_derecha).strip()
            fuerza_izquierda_str = str(fuerza_izquierda).strip()
            
            if fuerza_derecha_str != 'N/A' and fuerza_derecha_str != 'nan':
                response += f"\nBando Derecho:\n{fuerza_derecha_str}\n"
            if fuerza_izquierda_str != 'N/A' and fuerza_izquierda_str != 'nan':
                response += f"\nBando Izquierdo:\n{fuerza_izquierda_str}\n"
            
            return response
        
        # Si no se identifica la pregunta, retornar None
        return None
    
    def respond(self, user_input):
        """
        GENERAR RESPUESTA DEL CHATBOT
        
        Flujo:
        1. Tokenizar entrada del usuario
        2. Clasificar intención
        3. Retornar respuesta según intención:
           - Saludo -> respuesta predefinida
           - Despedida -> respuesta predefinida
           - Ayuda -> respuesta predefinida
           - Búsqueda -> buscar en CSV y retornar datos
        
        Parámetro:
        - user_input: lo que escribió el usuario
        
        Retorna: respuesta del chatbot
        """
        if not user_input.strip():
            return None
        
        # Paso 1: Tokenizar entrada
        tokens = self.tokenize(user_input)
        
        # Paso 2: Clasificar intención
        intent = self.classify_intent(tokens)
        
        # Paso 3: Retornar respuesta según intención
        if intent == 'greet':
            return self.responses['greet']
        elif intent == 'goodbye':
            return self.responses['goodbye']
        elif intent == 'help':
            return self.responses['help']
        else:
            # INTENCIÓN: ask_battle
            # Primero intentar responder preguntas de seguimiento sobre batalla actual
            if self.current_battle_data is not None:
                followup_response = self.answer_followup_question(user_input)
                if followup_response:
                    return followup_response
            
            # Si no es pregunta de seguimiento, buscar nueva batalla
            result = self.search_battle(user_input)
            if result:
                return result
            else:
                return f"\nNo encontre '{user_input}' en la base de datos."


def main():
    """
    FUNCIÓN PRINCIPAL - Ejecuta el chatbot
    
    Flujo:
    1. Mostrar menú de bienvenida
    2. Crear instancia del chatbot
    3. Loop infinito:
       - Pedir entrada al usuario
       - Procesar con chatbot
       - Mostrar respuesta
       - Salir si usuario escribe 'salir' o 'exit'
    """
    # Mostrar encabezado del programa
    print("\n" + "="*70)
    print("CHATBOT - PRIMERA GUERRA MUNDIAL")
    print("="*70)
    print("Framework: NLTK (Natural Language Toolkit)")
    print("Dataset: WWI Battles from Kaggle")
    print("="*70 + "\n")
    
    # Crear instancia del chatbot
    chatbot = ChatbotNLTK()
    
    # Verificar que se cargaron datos correctamente
    if chatbot.df is None:
        return
    
    # LOOP PRINCIPAL - Interactuar con usuario
    while True:
        try:
            # Pedir entrada al usuario
            user_input = input("Usuario: ").strip()
            
            # Ignorar entrada vacía
            if not user_input:
                continue
            
            # Salir si usuario escribe 'salir', 'exit' o 'quit'
            if user_input.lower() in ['salir', 'exit', 'quit']:
                print("\nHasta luego!\n")
                break
            
            # Procesar con chatbot y mostrar respuesta
            response = chatbot.respond(user_input)
            if response:
                print(response)
        
        except KeyboardInterrupt:
            # Si usuario presiona Ctrl+C
            print("\n\nInterrupción del usuario. Hasta luego!\n")
            break
        except Exception as e:
            print(f"Error: {e}")


# ===============================
# EJECUTAR PROGRAMA
# ===============================
# __name__ == "__main__" verifica que el script se ejecuta directamente
# (no importado como módulo de otro script)
if __name__ == "__main__":
    main()
