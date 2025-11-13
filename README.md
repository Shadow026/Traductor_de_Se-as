# 🎯 Sistema de Captura y Detección de Lenguaje de Señas# 🎯 Sistema de Captura y Detección de Lenguaje de Señas# 🎯 Sistema de Captura y Detección de Lenguaje de Señas



Un sistema completo para capturar, entrenar y detectar gestos de lenguaje de señas en tiempo real usando cámara web e inteligencia artificial.



---Un sistema completo para capturar, entrenar y detectar gestos de lenguaje de señas en tiempo real usando cámara web e inteligencia artificial.## ¿Qué hace este sistema?



## 🚀 Tutorial Básico



### Paso 1: Preparación (Primera Vez)---Sistema completo para **capturar, entrenar y detectar gestos de lenguaje de señas** en tiempo real usando una cámara web e inteligencia artificial.



**⚠️ IMPORTANTE:** `.venv` **NO se crea automáticamente**. Debes crear el entorno virtual manualmente en cada PC nueva.



```bash## 🚀 Tutorial Básico---

# 1. Crear entorno virtual NUEVO

python -m venv .venv



# 2. Activar entorno virtual### Paso 1: Instalación## 🚀 Inicio Rápido

.venv\Scripts\activate

```bash

# 3. Instalar todas las dependencias

pip install -r requirements.txt# Activar entorno virtual```bash

```

.venv\Scripts\activate# 1. Activar entorno virtual

**Para Linux/Mac:**

```bash.venv\Scripts\activate

# 1. Crear entorno (igual)

python -m venv .venv# (Opcional) Instalar dependencias si es necesario



# 2. Activar (diferente)pip install -r requirements.txt# 2. Ejecutar una de las tres aplicaciones:

source .venv/bin/activate

```python sign_language_capture_gui.py     # Capturar muestras

# 3. Instalar (igual)

pip install -r requirements.txtpython sign_language_trainer_gui.py     # Entrenar modelo

```

### Paso 2: Capturar Muestraspython sign_language_detector_gui.py    # Detectar gestos

### Paso 2: Iniciar Sesión (Próximas Veces)

```bash```

Si ya tienes `.venv` creado, solo activa el entorno:

```bashpython sign_language_capture_gui.py

# Windows

.venv\Scripts\activate```---



# Linux/Mac- Se abre la interfaz gráfica

source .venv/bin/activate

```- Presiona `[ESPACIO]` para capturar estática o `[R]` para grabar dinámica## � 3 Aplicaciones Principales



### Paso 3: Capturar Muestras- Te pedirá que ingreses la palabra

```bash

python sign_language_capture_gui.py- Realiza el gesto frente a la cámara### 1. **CAPTURA** - Grabar gestos

```

- Se abre la interfaz gráfica- Presiona `[D]` para eliminar última muestra```bash

- Presiona `[ESPACIO]` para capturar estática o `[R]` para grabar dinámica

- Te pedirá que ingreses la palabra- Presiona `[L]` para agregar más muestras a una palabra existentepython sign_language_capture_gui.py

- Realiza el gesto frente a la cámara

- Presiona `[D]` para eliminar última muestra- Presiona `[Q]` para salir```

- Presiona `[L]` para agregar más muestras a una palabra existente

- Presiona `[Q]` para salir- `[N]` = Nueva palabra



**Consejo:** Captura 50+ muestras por palabra desde diferentes ángulos.**Consejo:** Captura 50+ muestras por palabra desde diferentes ángulos.- `[L]` = Agregar a palabra existente (nueva función)



### Paso 4: Entrenar Modelo- `[C]` = Capturar muestra

```bash

python sign_language_trainer_gui.py### Paso 3: Entrenar Modelo- `[Q]` = Salir

```

- Selecciona las palabras que deseas entrenar```bash

- El sistema entrena automáticamente

- Genera un modelo (`sign_language_model.pkl`)python sign_language_trainer_gui.py### 2. **ENTRENAMIENTO** - Crear modelo



### Paso 5: Detectar Gestos``````bash

```bash

python sign_language_detector_gui.py- Selecciona las palabras que deseas entrenarpython sign_language_trainer_gui.py

```

- Se abre el video en tiempo real- El sistema entrena automáticamente```

- Realiza los gestos frente a la cámara

- El sistema detecta automáticamente- Genera un modelo (`sign_language_model.pkl`)- Entrena con todas tus muestras

- Presiona `[ESPACIO]` para pausar

- Presiona `[Q]` para salir- Usa algoritmo Random Forest



---### Paso 4: Detectar Gestos- Guarda modelo automáticamente



## 📁 Descripción de Archivos```bash



### 🐍 Archivos Python (Aplicaciones)python sign_language_detector_gui.py### 3. **DETECTOR** - Reconocer gestos



#### `sign_language_capture_gui.py` (PRINCIPAL - Captura)``````bash

**¿Qué hace?**

- Interfaz gráfica para capturar muestras de gestos- Se abre el video en tiempo realpython sign_language_detector_gui.py

- Detecta manos usando MediaPipe

- Guarda características de los gestos en JSON- Realiza los gestos frente a la cámara```



**Características:**- El sistema detecta automáticamente- Video en tiempo real

- Captura estática (foto) con `[ESPACIO]`

- Captura dinámica (video) con `[R]`- Presiona `[ESPACIO]` para pausar- Detecta gestos automáticamente

- Agregar muestras a palabras existentes con `[L]` (NEW)

- Panel lateral con controles- Presiona `[Q]` para salir- Muestra confianza del resultado

- Video en tiempo real

- Selector de cámara



**Salida:**------

- Archivos JSON en carpeta `sign_language_dataset/`

- Formato: `palabra_numero_tipo.json` (ej: hola_0_static.json)



---## 📁 Descripción de Archivos## � Flujo de Trabajo



#### `sign_language_detector_gui.py` (Detector)

**¿Qué hace?**

- Detecta y reconoce gestos en tiempo real### 🐍 Archivos Python (Aplicaciones)```

- Usa el modelo entrenado para predicciones

- Muestra confianza del resultadoDía 1: Captura "hola" → 100 muestras



**Características:**#### `sign_language_capture_gui.py` (PRINCIPAL - Captura)

- Video en vivo con detección de manos

- Muestra palabra detectada**¿Qué hace?**Día 2: Agrega más a "hola"

- Porcentaje de confianza

- Indicadores visuales por confianza- Interfaz gráfica para capturar muestras de gestos       Presiona [L] → Carga 100 → Captura 50 → Total: 150



**Requisitos:**- Detecta manos usando MediaPipe

- Debe existir modelo entrenado (`sign_language_model.pkl`)

- Guarda características de los gestos en JSONDía 3: Entrena modelo

---

       Usa todas las 150 muestras

#### `sign_language_trainer_gui.py` (Entrenamiento)

**¿Qué hace?****Características:**

- Entrena el modelo de IA con las muestras capturadas

- Usa algoritmo Random Forest- Captura estática (foto) con `[ESPACIO]`Día 4+: Detecta gestos en tiempo real

- Valida con cross-validation

- Captura dinámica (video) con `[R]`        Modelo reconoce "hola" con precisión mejorada

**Características:**

- Interfaz para seleccionar palabras- Agregar muestras a palabras existentes con `[L]` (NEW)```

- Entrena automáticamente

- Muestra métricas en tiempo real- Panel lateral con controles

- Exporta modelo como `sign_language_model.pkl`

- Video en tiempo real---

**Requisitos:**

- Debe haber muestras capturadas en `sign_language_dataset/`- Selector de cámara



---## ✨ Novedad en v2.1.0



#### `camera_config.py` (Configuración de Cámara)**Salida:**

**¿Qué hace?**

- Gestiona la configuración persistente de la cámara- Archivos JSON en carpeta `sign_language_dataset/`**Captura Incremental**: Agregar más muestras a palabras existentes sin perder datos.

- Lee/escribe configuración en `camera_config.json`

- Permite recordar la cámara seleccionada- Formato: `palabra_numero_tipo.json` (ej: hola_0_static.json)



**Funciones principales:**---

- `read_default_camera()` - Lee cámara guardada

- `write_default_camera(index)` - Guarda cámara seleccionada---



---## � Archivos



#### `interfaz_grafica.py` (Menú Principal - Opcional)#### `sign_language_detector_gui.py` (Detector)

**¿Qué hace?**

- Menú gráfico con botones para las 3 aplicaciones**¿Qué hace?**```

- Acceso rápido a Capturador, Entrenador y Detector

- Detecta y reconoce gestos en tiempo realProyecto/

**Uso:**

- Ejecuta: `python interfaz_grafica.py`- Usa el modelo entrenado para predicciones├── sign_language_capture_gui.py    ← Captura

- Click en botones para abrir cada aplicación

- Muestra confianza del resultado├── sign_language_detector_gui.py   ← Detector

---

├── sign_language_trainer_gui.py    ← Entrenar

### 📊 Archivos de Datos

**Características:**├── camera_config.py                ← Config cámara

#### `sign_language_dataset/` (Carpeta - Base de Datos)

**¿Qué contiene?**- Video en vivo con detección de manos├── camera_config.json              ← Persistencia

- Archivos JSON con todas las muestras capturadas

- Organizados por palabra- Muestra palabra detectada├── sign_language_dataset/          ← Datos (JSON)



**Formato de archivo:**- Porcentaje de confianza├── sign_language_model.pkl         ← Modelo

```json

{- Indicadores visuales por confianza└── requirements.txt                ← Dependencias

  "features": [0.123, 0.456, ..., 0.789],

  "label": "hola"```

}

```**Requisitos:**



**Estructura:**- Debe existir modelo entrenado (`sign_language_model.pkl`)---

```

sign_language_dataset/

├── hola_0_static.json

├── hola_1_static.json---## � Requisitos

├── hola_2_dynamic.json

├── adiós_0_static.json

└── ...

```#### `sign_language_trainer_gui.py` (Entrenamiento)- Python 3.7+



**Nota:** Se crea automáticamente al capturar.**¿Qué hace?**- Cámara web



---- Entrena el modelo de IA con las muestras capturadas- Dependencias en requirements.txt



#### `sign_language_model.pkl` (Archivo - Modelo IA)- Usa algoritmo Random Forest

**¿Qué es?**

- Modelo de Machine Learning entrenado- Valida con cross-validation---

- Formato: Python pickle (binario)



**¿Cómo se crea?**

- Se genera al ejecutar `sign_language_trainer_gui.py`**Características:****¡Listo para usar!** 🎉



**¿Cómo se usa?**- Interfaz para seleccionar palabras

- `sign_language_detector_gui.py` lo carga automáticamente- Entrena automáticamente

- Muestra métricas en tiempo real

**Tamaño típico:** 100-500 KB- Exporta modelo como `sign_language_model.pkl`



---**Requisitos:**

- Debe haber muestras capturadas en `sign_language_dataset/`

### ⚙️ Archivos de Configuración

---

#### `camera_config.json` (Configuración Persistente)

**¿Qué contiene?**#### `camera_config.py` (Configuración de Cámara)

```json**¿Qué hace?**

{- Gestiona la configuración persistente de la cámara

  "default_camera": 0- Lee/escribe configuración en `camera_config.json`

}- Permite recordar la cámara seleccionada

```

**Funciones principales:**

**¿Cuándo se crea?**- `read_default_camera()` - Lee cámara guardada

- Automáticamente al usar el selector de cámaras- `write_default_camera(index)` - Guarda cámara seleccionada



**¿Para qué sirve?**---

- Recuerda la cámara seleccionada en la próxima ejecución

#### `interfaz_grafica.py` (Menú Principal - Opcional)

---**¿Qué hace?**

- Menú gráfico con botones para las 3 aplicaciones

#### `requirements.txt` (Dependencias)- Acceso rápido a Capturador, Entrenador y Detector

**¿Qué contiene?**

- Lista de todas las librerías necesarias**Uso:**

- Ejecuta: `python interfaz_grafica.py`

**Librerías principales:**- Click en botones para abrir cada aplicación

- `opencv-python` - Procesamiento de video

- `mediapipe` - Detección de manos---

- `scikit-learn` - Machine Learning

- `numpy` - Cálculos numéricos### 📊 Archivos de Datos

- `Pillow` - Procesamiento de imágenes

#### `sign_language_dataset/` (Carpeta - Base de Datos)

**¿Cómo usar?****¿Qué contiene?**

```bash- Archivos JSON con todas las muestras capturadas

pip install -r requirements.txt- Organizados por palabra

```

**Formato de archivo:**

---```json

{

## 🎮 Controles Principales  "features": [0.123, 0.456, ..., 0.789],

  "label": "hola"

| Tecla | Acción | En qué aplicación |}

|-------|--------|------------------|```

| `[ESPACIO]` | Capturar estática | Captura |

| `[R]` | Grabar dinámica | Captura |**Estructura:**

| `[L]` | Cargar palabra existente | Captura (NEW) |```

| `[N]` | Nueva palabra | Captura |sign_language_dataset/

| `[D]` | Eliminar última | Captura |├── hola_0_static.json

| `[S]` | Estadísticas | Captura |├── hola_1_static.json

| `[E]` | Eliminar palabra | Captura |├── hola_2_dynamic.json

| `[Q]` | Salir | Todas |├── adiós_0_static.json

| `[ESPACIO]` | Pausar/Reanudar | Detector |└── ...

```

---

**Nota:** Se crea automáticamente al capturar.

## 📈 Flujo Completo de Trabajo

---

```

DÍA 1: CAPTURAR PRIMERA PALABRA#### `sign_language_model.pkl` (Archivo - Modelo IA)

├─ Ejecutar: python sign_language_capture_gui.py**¿Qué es?**

├─ Presionar: [ESPACIO]- Modelo de Machine Learning entrenado

├─ Ingresar: "hola"- Formato: Python pickle (binario)

├─ Capturar: 50+ muestras

└─ Guardar: JSON files en dataset/**¿Cómo se crea?**

- Se genera al ejecutar `sign_language_trainer_gui.py`

DÍA 2: AGREGAR MÁS MUESTRAS (NEW en v2.1)

├─ Ejecutar: python sign_language_capture_gui.py**¿Cómo se usa?**

├─ Presionar: [L]- `sign_language_detector_gui.py` lo carga automáticamente

├─ Seleccionar: "hola"

├─ Se cargan: 50 muestras previas**Tamaño típico:** 100-500 KB

├─ Capturar: 30+ muestras más

└─ Total: 80+ muestras---



DÍA 3: ENTRENAR### ⚙️ Archivos de Configuración

├─ Ejecutar: python sign_language_trainer_gui.py

├─ Seleccionar: "hola"#### `camera_config.json` (Configuración Persistente)

├─ Entrenar: Genera modelo**¿Qué contiene?**

└─ Guardar: model.pkl```json

{

DÍA 4+: DETECTAR  "default_camera": 0

├─ Ejecutar: python sign_language_detector_gui.py}

├─ Realizar: Gesto "hola"```

└─ Resultado: "hola" detectado con XX% confianza

```**¿Cuándo se crea?**

- Automáticamente al usar el selector de cámaras

---

**¿Para qué sirve?**

## 💡 Tips y Consejos- Recuerda la cámara seleccionada en la próxima ejecución



**Para mejores resultados:**---

- ✅ Captura desde múltiples ángulos

- ✅ Captura en diferente iluminación#### `requirements.txt` (Dependencias)

- ✅ Realiza gestos a diferente velocidad**¿Qué contiene?**

- ✅ Captura 50+ muestras por palabra- Lista de todas las librerías necesarias

- ✅ Mantén las manos siempre visibles

**Librerías principales:**

**Solución de problemas:**- `opencv-python` - Procesamiento de video

- Si la detección es lenta → Cierra otras aplicaciones que usen cámara- `mediapipe` - Detección de manos

- Si no detecta mano → Acerca la mano a la cámara- `scikit-learn` - Machine Learning

- Si los resultados son imprecisos → Captura más muestras- `numpy` - Cálculos numéricos

- Si no hay video → Verifica que la cámara esté conectada- `Pillow` - Procesamiento de imágenes



---**¿Cómo usar?**

```bash

## 🏗️ Estructura Generalpip install -r requirements.txt

```

```

Proyecto/---

├── sign_language_capture_gui.py      ← Captura de muestras

├── sign_language_detector_gui.py     ← Detección en vivo## 🎮 Controles Principales

├── sign_language_trainer_gui.py      ← Entrenamiento

├── camera_config.py                  ← Gestión de cámara| Tecla | Acción | En qué aplicación |

├── interfaz_grafica.py               ← Menú (opcional)|-------|--------|------------------|

│| `[ESPACIO]` | Capturar estática | Captura |

├── sign_language_dataset/            ← Datos (muestras JSON)| `[R]` | Grabar dinámica | Captura |

├── sign_language_model.pkl           ← Modelo IA| `[L]` | Cargar palabra existente | Captura (NEW) |

│| `[N]` | Nueva palabra | Captura |

├── camera_config.json                ← Configuración| `[D]` | Eliminar última | Captura |

├── requirements.txt                  ← Dependencias| `[S]` | Estadísticas | Captura |

└── README.md                         ← Esta guía| `[E]` | Eliminar palabra | Captura |

```| `[Q]` | Salir | Todas |

| `[ESPACIO]` | Pausar/Reanudar | Detector |

---

---

## 🚀 Inicio Rápido Resumen

## 📈 Flujo Completo de Trabajo

```bash

# PRIMERA VEZ EN ESTA PC:```

python -m venv .venvDÍA 1: CAPTURAR PRIMERA PALABRA

.venv\Scripts\activate├─ Ejecutar: python sign_language_capture_gui.py

pip install -r requirements.txt├─ Presionar: [ESPACIO]

├─ Ingresar: "hola"

# PRÓXIMAS VECES:├─ Capturar: 50+ muestras

.venv\Scripts\activate└─ Guardar: JSON files en dataset/



# LUEGO EJECUTAR (elige una):DÍA 2: AGREGAR MÁS MUESTRAS (NEW en v2.1)

python sign_language_capture_gui.py      # Captura├─ Ejecutar: python sign_language_capture_gui.py

python sign_language_trainer_gui.py      # Entrenar├─ Presionar: [L]

python sign_language_detector_gui.py     # Detectar├─ Seleccionar: "hola"

python interfaz_grafica.py               # Menú├─ Se cargan: 50 muestras previas

```├─ Capturar: 30+ muestras más

└─ Total: 80+ muestras

---

DÍA 3: ENTRENAR

**¡Listo para empezar!** 🎉├─ Ejecutar: python sign_language_trainer_gui.py

├─ Seleccionar: "hola"
├─ Entrenar: Genera modelo
└─ Guardar: model.pkl

DÍA 4+: DETECTAR
├─ Ejecutar: python sign_language_detector_gui.py
├─ Realizar: Gesto "hola"
└─ Resultado: "hola" detectado con XX% confianza
```

---

## 💡 Tips y Consejos

**Para mejores resultados:**
- ✅ Captura desde múltiples ángulos
- ✅ Captura en diferente iluminación
- ✅ Realiza gestos a diferente velocidad
- ✅ Captura 50+ muestras por palabra
- ✅ Mantén las manos siempre visibles

**Solución de problemas:**
- Si la detección es lenta → Cierra otras aplicaciones que usen cámara
- Si no detecta mano → Acerca la mano a la cámara
- Si los resultados son imprecisos → Captura más muestras
- Si no hay video → Verifica que la cámara esté conectada

---

## 🏗️ Estructura General

```
Proyecto/
├── sign_language_capture_gui.py      ← Captura de muestras
├── sign_language_detector_gui.py     ← Detección en vivo
├── sign_language_trainer_gui.py      ← Entrenamiento
├── camera_config.py                  ← Gestión de cámara
├── interfaz_grafica.py               ← Menú (opcional)
│
├── sign_language_dataset/            ← Datos (muestras JSON)
├── sign_language_model.pkl           ← Modelo IA
│
├── camera_config.json                ← Configuración
├── requirements.txt                  ← Dependencias
└── README.md                         ← Esta guía
```

---

## 🚀 Inicio Rápido

```bash
# 1. Activar entorno
.venv\Scripts\activate

# 2. Capturar (opción A - directo)
python sign_language_capture_gui.py

# 2. Capturar (opción B - con menú)
python interfaz_grafica.py

# 3. Entrenar (desde menú o directo)
python sign_language_trainer_gui.py

# 4. Detectar (desde menú o directo)
python sign_language_detector_gui.py
```

---

**¡Listo para empezar!** 🎉
