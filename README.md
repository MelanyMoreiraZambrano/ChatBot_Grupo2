# Chatbot - Primera Guerra Mundial

Sistema inteligente de consulta sobre batallas de la Primera Guerra Mundial (1914-1918) con interfaz web moderna y soporte multiidioma (español e inglés).

## Características

- **309 Batallas**: Base de datos completa de todas las batallas de la WWI
- **Interfaz Web Moderna**: Chat tipo messenger con diseño militar
- **Búsqueda Inteligente**: Tolera palabras incompletas y errores ortográficos
- **Preguntas de Seguimiento**: Continúa consultando la misma batalla sin repetir el nombre
- **Información Detallada**: 
  - Ubicación y fechas
  - Beligerantes (bandos que participaron)
  - Fuerzas disponibles
  - Bajas y pérdidas
  - Enlaces a Wikipedia
- **Soporte Multiidioma**: Español e inglés

## Requisitos

- **Python 3.8+**
- **pip** (gestor de paquetes)
- Navegador web moderno

## Instalación Rápida

### 1. Descargar el Proyecto

```bash
cd C:\Users\tu_usuario\Desktop\ChatBot_Grupo2
```

### 2. Crear Entorno Virtual (si no existe)

```powershell
python -m venv venv
```

### 3. Activar Entorno Virtual

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
venv\Scripts\activate
```

### 4. Instalar Dependencias

```bash
pip install -r requirements.txt
```

## Cómo Usar

### Opción 1: Interfaz Web (Recomendado)

**Paso 1: Iniciar el servidor**

```powershell
.\venv\Scripts\python.exe app.py
```

Deberías ver:
```
SERVIDOR FLASK - CHATBOT WWI
Abre tu navegador en: http://localhost:5000
```

**Paso 2: Abrir en navegador**

- Abre tu navegador (Chrome, Firefox, Edge, etc.)
- Ve a: `http://localhost:5000`
- ¡Listo! Comienza a hacer preguntas

**Paso 3: Detener el servidor**

- Presiona `Ctrl+C` en la terminal

### Opción 2: Terminal Interactiva

```powershell
.\venv\Scripts\python.exe main.py
```

Luego escribe:
```
Usuario: Battle of Champagne
Usuario: ¿Quién ganó?
Usuario: salir
```

## Ejemplos de Uso

### Búsqueda Inicial

```
Usuario: Battle of Champagne
Bot: [Muestra información completa de la batalla]
```

### Preguntas de Seguimiento

Después de consultar una batalla, puedes hacer preguntas adicionales:

```
Usuario: ¿Cuantas bajas tuvo?
Bot: [Muestra bajas de Champagne]

Usuario: ¿Donde fue ubicada?
Bot: [Muestra ubicación]

Usuario: ¿Quien gano?
Bot: [Muestra el ganador]
```

### Búsqueda Tolerante a Errores

El chatbot entiende palabras incompletas o mal escritas:

```
Usuario: quie gano          (en lugar de "quien gano")
Bot: [Entiende y responde correctamente]

Usuario: bajas tuvo         (con tilde faltante)
Bot: [Sigue funcionando]
```

### Cambiar de Batalla

```
Usuario: Battle of Gaza
Bot: [Carga información de Gaza]

Usuario: ¿Cuantas bajas?
Bot: [Muestra bajas de Gaza, no de Champagne]
```

## 📂 Estructura del Proyecto

```
ChatBot_Grupo2/
├── main.py                 # Chatbot con NLTK
├── app.py                  # Servidor Flask
├── requirements.txt        # Dependencias
├── README.md              # Este archivo
│
├── templates/
│   └── index.html         # Interfaz web
│
├── static/
│   ├── style.css          # Estilos CSS militares
│   └── script.js          # Lógica JavaScript
│
├── data/
│   ├── WW1_Data.csv       # Dataset con 309 batallas
│   ├── WW1_Data_Español.csv  # Versión traducida
│   ├── nlu.yml            # Estructura Rasa
│   ├── stories.yml        # Historias
│   └── rules.yml          # Reglas
│
└── venv/                  # Entorno virtual (no incluido)
```

## Dependencias

Las dependencias necesarias están en `requirements.txt`:

```
pandas>=1.3.0     # Manipulación de datos CSV
nltk>=3.7         # Procesamiento de lenguaje natural
flask              # Servidor web
```

Para instalar manualmente:
```bash
pip install pandas nltk flask
```

## Cómo Funciona

### Chatbot (main.py)

- **NLTK (Natural Language Toolkit)**: Procesa y tokeniza el texto
- **SequenceMatcher**: Busca palabras similares tolerando errores
- **Pandas**: Carga y busca en el CSV

### Flujo de Procesamiento

1. Usuario escribe mensaje
2. Tokenización (convierte en palabras)
3. Clasificación de intención:
   - Saludo → "Hola!"
   - Despedida → "Hasta luego!"
   - Pregunta → Busca en base de datos
4. Búsqueda y respuesta

### Servidor Flask (app.py)

- **Ruta `/`**: Sirve la interfaz web (index.html)
- **Ruta `/chat`**: Procesa mensajes del usuario
- **Puerto 5000**: Por defecto

## Base de Datos

**Archivo**: `data/WW1_Data.csv`

**Contenido**:
- 309 batallas de la Primera Guerra Mundial
- Columnas: Nombre, Ubicación, Fechas, Resultado, Beligerantes, Fuerzas, Bajas
- Fuente: Kaggle (dataset público)

**Ejemplos de batallas**:
- Battle of Champagne
- Battle of Soissons
- Battle of Gaza
- Battle of Krithia
- Battle of Transylvania
- Y 304 más...

## Interfaz Web

### Características de Diseño

- **Colores Militares**:
  - Verde Oliva (#556B2F) - Principal
  - Marrón Oscuro (#8B4513) - Secundario
  - Gris Metálico (#708090) - Acentos
  - Oro (#DAA520) - Destacados

- **Responsivo**: Funciona en desktop y móvil
- **Chat en Tiempo Real**: Sin recarga de página
- **Botones Rápidos**: Acceso directo a batallas populares

## Solución de Problemas

### Error: "No module named 'pandas'"

```bash
pip install pandas
```

### Error: "NLTK: No 'punkt_tab' found"

El chatbot descarga automáticamente los recursos necesarios al iniciarse.

### Error: "Port 5000 already in use"

Cambiar puerto en `app.py`:
```python
app.run(debug=True, port=5001)  # Usar puerto 5001
```

### CSV no se carga

Verificar que el archivo existe:
```
data/WW1_Data.csv
```

Debe estar en la carpeta `data/`

## Preguntas Soportadas

El chatbot entiende:

**Beligerantes/Bandos**:
- "¿Quién peleó?"
- "¿Cuales fueron los beligerantes?"
- "¿Contra quién?"

**Bajas**:
- "¿Cuantas bajas hubo?"
- "¿Muertes?"
- "¿Pérdidas?"

**Resultado**:
- "¿Quien ganó?"
- "¿Cual fue el resultado?"
- "¿Victoria o derrota?"

**Ubicación**:
- "¿Donde fue?"
- "¿Ubicacion?"
- "¿En qué país?"

**Fechas**:
- "¿Cuando ocurrió?"
- "¿Fechas?"
- "¿Duración?"

**Fuerzas**:
- "¿Cuantos soldados?"
- "¿Tropas?"
- "¿Efectivos?"

## 🔐 Seguridad

- Aplicación local (no expone datos a internet)
- Sin API externa
- Base de datos estática
- Sin autenticación requerida (uso local)

## Soporte

Si hay problemas:

1. Verificar que Python 3.8+ está instalado
2. Verificar que las dependencias están instaladas
3. Verificar que los archivos CSV existen en `data/`
4. Revisar los mensajes de error en la terminal

## Licencia

Dataset: Kaggle (Creative Commons)
Código: Desarrollo propio

## Información del Desarrollador

**Proyecto**: Chatbot WWI
**Framework**: NLTK + Flask
**Versión**: 1.0
**Fecha**: Diciembre 2025

---

## Inicio Rápido (Resumen)

```bash
# 1. Navegar a la carpeta
cd C:\Users\tu_usuario\Desktop\ChatBot_Grupo2

# 2. Activar entorno
.\venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Iniciar servidor
.\venv\Scripts\python.exe app.py

# 5. Abrir navegador
# http://localhost:5000

# 6. ¡Disfrutar!
```

---

**¡Disfruta explorando la historia de la Primera Guerra Mundial!**
