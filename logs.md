# ARTC WAS BASHED — Logs de Desarrollo

> Historial completo de cambios, explicación de arquitectura y memoria del proyecto.
> Autor: Francisco Alonso Olaya Girón
> Motor: Python 3.11 + Pygame 2.6.1

---

## SESIÓN 1 — 31/05/2026 · Construcción del MVP Nivel 1

### Resumen de la sesión
Se construyó desde cero el MVP completo del Nivel 1 según el PRD `PRD_ARTC_was_bashed.md`.
Total: **20 archivos creados**, juego funcional y lanzable con `py -3 main.py`.

---

## Estructura del proyecto

```
artc-was-bashed/
├── main.py                    ← Entry point del juego
├── game.py                    ← GameManager + GameState (cerebro del juego)
├── settings.py                ← Constantes globales: colores, estados, config
├── requirements.txt           ← pygame>=2.0.0
├── logs.md                    ← Este archivo
│
├── data/
│   └── levels.json            ← Preguntas MCQ y configuración de nodos
│
├── screens/
│   ├── main_menu.py           ← Menú principal (terminal 80s)
│   ├── briefing.py            ← Briefing del Jefe antes de cada nivel
│   ├── result.py              ← Pantalla de resultado por minijuego
│   ├── game_over.py           ← Game Over (carta de demanda legal)
│   └── victory.py             ← Victoria Nivel 1 (confetti + stats)
│
├── minigames/
│   ├── mcq.py                 ← Motor MCQ (opción múltiple de código)
│   └── node_connector.py      ← Motor Node Connector (ruteo de red)
│
├── ui/
│   ├── hud.py                 ← HUD persistente (vidas, timer, coins)
│   └── dialog_box.py          ← Caja de diálogo con efecto typewriter
│
├── helpers/
│   └── ai_hint.py             ← Pistas offline para el comodín IA
│
└── entities/
    └── __init__.py            ← Reservado para sprites de personajes (futuro)
```

---

## Arquitectura: State Machine

El juego funciona como una **máquina de estados**. En cada momento el juego está en exactamente un estado, y solo transiciona cuando ocurre una señal específica.

```
MENU
 └─► BRIEFING  (al presionar "Iniciar Desafío")
      └─► PLAYING  (al presionar SPACE en briefing)
           ├─► RESULT  (al terminar cualquier minijuego)
           │    ├─► PLAYING  (si hay más minijuegos en el nivel)
           │    └─► VICTORY  (si se completaron los 3 minijuegos)
           └─► GAME_OVER  (si vidas llegan a 0)

GAME_OVER ─► BRIEFING  (retry) o MENU
VICTORY   ─► MENU
```

### Cómo funciona el sistema de señales

Cada pantalla/minijuego tiene un atributo `signal = None`. Cuando ocurre un evento importante (respuesta correcta, tiempo agotado, etc.) se asigna un dict como:

```python
self.signal = {'action': 'minigame_success', 'errors': 0}
```

El `GameManager` en su método `update()` llama a `current_screen.update(dt)` y si recibe una señal distinta de `None`, la procesa en `_process_signal()` para cambiar de estado.

---

## Archivos — Explicación detallada

---

### `settings.py`
**Propósito:** Repositorio de todas las constantes del juego. Al centralizar aquí los valores, cualquier cambio de color, costo de comodín o dimensión se aplica a todo el juego automáticamente.

**Constantes principales:**
- `WIDTH = 1280`, `HEIGHT = 720` — Resolución 16:9 según el PRD.
- **Paleta terminal:** `BLACK=(13,13,13)`, `GREEN=(0,255,65)`, `RED=(255,45,45)`, `GOLD=(255,215,0)`.
- **Estados:** `S_MENU`, `S_BRIEFING`, `S_PLAYING`, `S_RESULT`, `S_GAMEOVER`, `S_VICTORY`.
- **Economía:** `COINS_PERFECT=3`, `COINS_ERROR=1`, `COINS_BONUS=5`.
- **Costos de comodines:** `COST_YT=3`, `COST_AI=5`, `COST_CAFE=2`.
- `HUD_H = 80` — Altura fija del HUD en la parte superior. Todo el contenido del juego dibuja debajo de `y=80`.
- `FEEDBACK_T = 1.6` — Segundos que dura el flash de feedback (correcto/incorrecto) antes de avanzar.
- `NODE_R = 30` — Radio en píxeles de cada nodo en el minijuego de red.

---

### `data/levels.json`
**Propósito:** Almacena toda la data del juego separada del código. Siguiendo el PRD, permite agregar preguntas o niveles sin tocar Python.

**Estructura:**
```json
{
  "levels": [
    {
      "id": 1,
      "name": "Autenticacion Rota",
      "briefing": "Texto del mensaje del Jefe...",
      "minigames": [ {...}, {...}, {...} ]
    }
  ]
}
```

**Minijuego tipo `mcq`:**
- `code_lines`: Array de strings, cada uno es una línea de código para mostrar en el panel terminal.
- `options`: Array de 4 strings (A, B, C, D).
- `correct`: Índice (0-3) de la opción correcta.
- `hint_youtube`: Texto que aparece cuando el jugador usa el comodín YouTube (describe qué opciones se eliminan).
- `hint_ai`: Texto completo de pista para el comodín IA.
- `time`: Segundos del timer para este puzzle.

**Minijuego tipo `node_connector`:**
- `nodes`: Array de nodos con `id`, `x`, `y` (coordenadas absolutas de pantalla), `type` (`source`/`normal`/`infected`/`destination`), `label`.
- `connections`: Array de pares `[a, b]` indicando qué nodos están conectados entre sí (bidireccional).
- Los nodos de tipo `infected` causan fallo inmediato si el jugador los toca.

**Nivel 1 — Minijuegos definidos:**
1. MCQ: Identificar `hardcoded password` en código Python. Correcta: opción A.
2. MCQ: Identificar línea con SQL Injection. Correcta: opción B.
3. Node Connector: 9 nodos (2 infectados), trazar ruta de SRC a DST.

---

### `main.py`
**Propósito:** Entry point mínimo. Inicializa pygame, crea la ventana y ejecuta el game loop.

**Decisiones de diseño:**
- `os.chdir(os.path.dirname(__file__))` — Garantiza que los paths relativos (como `data/levels.json`) funcionen sin importar desde dónde se lance el script.
- `dt = min(clock.tick(FPS) / 1000.0, 0.05)` — El `min(..., 0.05)` limita el delta time a 50ms máximo. Evita que si la ventana se congela o se arrastra, el juego "salte" grandes períodos de tiempo y rompa la física o los timers.
- El orden `update → fill → draw → flip` es el estándar pygame. `fill(BG)` limpia la pantalla entre frames para evitar ghosting.

---

### `game.py`
**Propósito:** Contiene `GameState` (datos compartidos) y `GameManager` (controlador de estados).

**`GameState`:**
Objeto simple que almacena el estado mutable del jugador:
- `lives`: Vidas actuales (3 al inicio).
- `coins`: Monedas acumuladas.
- `current_level`: Índice del nivel activo (0-indexed).
- `current_minigame`: Índice del minijuego activo dentro del nivel.
- `errors_this_minigame`: Contador de errores en el minijuego actual (determina cuántos coins se ganan).

**`GameManager._switch_to(state)`:**
Método central que construye la pantalla/minijuego correspondiente al estado destino. Hace `import` local (dentro del método) para evitar importaciones circulares al inicio del módulo.

**`GameManager._load_fonts()`:**
Carga el diccionario de fuentes una sola vez. Usa `Consolas` (disponible en Windows 10+) por su aspecto monospace perfecto para la estética terminal. Todas las pantallas reciben este dict y usan `fonts['body']`, `fonts['title']`, etc.

**`GameManager._make_scanlines()`:**
Genera una superficie `SRCALPHA` con líneas horizontales negras semitransparentes cada 2 píxeles. Se dibuja sobre todo el frame al final de `draw()` para simular el efecto CRT/scanlines de los monitores de los 80s.

---

### `ui/hud.py`
**Propósito:** HUD persistente que aparece en la franja superior (0 a 80px) de todas las pantallas de juego.

**Componentes del HUD (de izquierda a derecha):**
1. **Vidas:** 3 rectángulos con "!" rojo. Los que superan `state.lives` se muestran en gris oscuro para indicar advertencias consumidas.
2. **Info del nivel:** Nombre del nivel y número de minijuego actual/total, centrado.
3. **Timer:** Número de segundos en verde (>10s) o rojo (≤10s), más una barra de progreso proporcional debajo.
4. **Coins:** Contador en dorado a la derecha.

**`configure(level_name, mg_num, mg_total)`:** Método que deben llamar los minijuegos al crearse para que el HUD sepa qué mostrar.

---

### `ui/dialog_box.py`
**Propósito:** Caja de diálogo reutilizable con efecto typewriter (texto que aparece letra por letra).

**`_chars_shown`:** Float que incrementa cada frame por `char_speed * dt`. Se trunca a `int` para saber cuántos caracteres mostrar. Esto crea la ilusión de escritura progresiva.

**`_wrap_text(text, max_w, font)`:** Método estático que hace word-wrap midiendo con `font.size(word)[0]` (píxeles reales del texto renderizado). Más preciso que contar caracteres porque las fuentes no siempre son monospaced perfectas.

**`skip()`:** Usado cuando el jugador presiona SPACE durante la animación. Fuerza `_chars_shown` al máximo y activa el cursor parpadeante de "continuar".

---

### `minigames/mcq.py`
**Propósito:** Motor completo del minijuego de opción múltiple.

**Flujo interno:**
1. Se construye con `data` del JSON, `game_state`, `level_name` y `mg_total`.
2. En cada frame: si no está respondido, decrementa el timer. Si llega a 0: `_trigger_feedback('timeout')`.
3. Al hacer click en una opción: `_pick(idx)` compara con `self.correct`. Si es correcto: `_trigger_feedback('correct')`. Si no: suma 1 a `errors_this_minigame` y `_trigger_feedback('wrong')`.
4. `feedback_timer` cuenta hacia atrás tras responder. Al llegar a 0 emite la señal final.

**Comodines:**
- `_use_yt()`: Descuenta `COST_YT` coins y llena `self.eliminated` con 2 índices incorrectos aleatorios. Las opciones eliminadas se dibujan en gris oscuro y no son clickeables.
- `_use_ai()`: Descuenta `COST_AI` y pone `self.ai_text` con el hint del JSON. Muestra un panel cyan al pie del juego.
- `_use_cafe()`: Descuenta `COST_CAFE` y agrega 10 segundos al timer actual.

**Dibujo del panel de código:**
- Fondo `PANEL_DK` con borde verde oscuro.
- Barra de título con `GREEN_DIM`.
- Cada línea se dibuja con número de línea en gris + código en verde. Las líneas que empiezan con `#` se dibujan en `GRAY_LT` para simular syntax highlighting de comentarios.

**Feedback overlay:**
- Surface `SRCALPHA` semitransparente en verde/rojo/naranja según resultado.
- Texto grande centrado mientras dura `feedback_timer`.

---

### `minigames/node_connector.py`
**Propósito:** Motor del minijuego de ruteo de red.

**Grafo:**
- `_build_adj()` construye un diccionario `{node_id: set(connected_ids)}` a partir del array `connections` del JSON.
- `_are_connected(a, b)` consulta este dict para validar si dos nodos pueden conectarse.

**Interacción del jugador:**
1. Primer click debe ser en el nodo `source`.
2. Clicks siguientes en nodos adyacentes al último de la ruta.
3. Si el nodo clickeado es `infected`: fallo inmediato (`-1 advertencia`).
4. Si llega al `destination`: auto-submit.
5. RESET borra `self.path` completamente.
6. SUBMIT manual valida que `path[0]` sea source y `path[-1]` sea destination.

**`_node_at(pos)`:** Itera todos los nodos y devuelve el id del primero cuya distancia euclidiana al click sea ≤ `NODE_R + 6` (margen de tolerancia para clicks).

**Animación de infectados:**
```python
pulse_val = abs(math.sin(self._pulse))
r = int(80 + 100 * pulse_val)
fill = (r, 10, 10)
```
`self._pulse` incrementa cada frame por `dt * 3.0`. El seno produce un valor oscilante entre 0 y 1, que se mapea a un rojo que pulsa entre oscuro y brillante.

**Grid estilo Matrix:**
`_draw_grid()` dibuja puntos de 1px en una grilla de 40px en ambos ejes, en verde muy oscuro, para dar profundidad visual al fondo.

---

### `screens/main_menu.py`
**Propósito:** Pantalla de inicio con estética de terminal hacker de los 80s.

**Elementos visuales:**
- 4 líneas de texto del sistema en verde oscuro (`_LINES`) para contexto narrativo.
- Título "ARTC WAS BASHED" renderizado 3 veces con offsets para efecto glow: `GREEN_DIM` (+3px), `GREEN_DK` (+2px), `GREEN` (posición real).
- Subtítulo con efecto glitch: `math.sin(self._glitch * 5) * 2` aplica un desplazamiento horizontal oscilante de ±2px.
- Menú de 4 opciones como botones rectangulares. La opción seleccionada tiene fondo verde oscuro, borde verde brillante y prefijo `█` parpadeante.
- Pantallas de controles y créditos como overlays (`_draw_overlay_panel`).

**Navegación:**
- Teclado: flechas arriba/abajo o W/S para moverse, ENTER/SPACE para seleccionar.
- Mouse: hover sobre opciones actualiza `_selected`; click activa la opción.

---

### `screens/briefing.py`
**Propósito:** Presenta el contexto narrativo del nivel. El Jefe (NPC) envía un mensaje via "Teams Corp" antes de cada nivel.

**`_draw_boss(x, y)`:** Dibuja el personaje del Jefe usando primitivas pygame:
- Elipse para la cabeza con color de piel.
- Rectángulo para el cabello.
- Rectángulos para los ojos enojados con detalle rojo.
- Arco para la boca tensa.
- Cuerpo con saco gris y corbata roja (polígono).
- Etiqueta "JEFE" en dorado debajo.

**Interacción:**
- SPACE/click durante la animación: llama a `dialog.skip()` para mostrar todo el texto inmediatamente.
- SPACE/click cuando `dialog.done == True`: emite señal `begin_minigames`.

---

### `screens/result.py`
**Propósito:** Pausa breve entre minijuegos para mostrar el resultado.

**Auto-avance:** Si el jugador no interactúa, a los 2.5 segundos emite automáticamente `continue_after_result`. Esto evita que el juego quede bloqueado si el usuario no sabe que debe presionar algo.

**Mensaje del Jefe:** Texto irónico diferente según si ganó o perdió, para mantener la narrativa cómica durante el juego.

---

### `screens/game_over.py`
**Propósito:** Pantalla de Game Over temática — carta de demanda legal.

**Carta de demanda:**
- Panel con color `(230, 225, 210)` (papel envejecido) con borde `(180, 160, 140)`.
- Texto en colores oscuros cálidos para simular tinta sobre papel.
- Nombre ficticio de abogado y monto exagerado para el humor.

**Sello "DEMANDADO":**
- Aparece 1.2 segundos después de entrar a la pantalla (`self._time > 1.2`).
- `_stamp_t` va de 0 a 1 controlando la opacidad (`alpha = stamp_t * 255`).
- El ángulo arranca en -28° + 40° de desviación que decrece a medida que `stamp_t → 1`, simulando el sello cayendo en su posición final.
- Se dibuja en una Surface temporal que se rota con `pygame.transform.rotate()`.

**Botones:** `[R]` para reintentar el nivel desde el briefing, `[ESC]` para volver al menú.

---

### `screens/victory.py`
**Propósito:** Celebración al completar el Nivel 1.

**Sistema de partículas confetti:**
80 partículas con posición, velocidad, tamaño y rotación aleatorias. En cada `update(dt)` se aplica la física:
```python
p['x'] += p['vx'] * dt
p['y'] += p['vy'] * dt
p['rot'] = (p['rot'] + p['rot_v'] * dt) % 360
```
Al salir por el fondo de pantalla (`y > HEIGHT + 20`) se reinsertan por arriba con posición aleatoria, creando lluvia continua.

**Título animado con escala pulsante:**
```python
scale = 1.0 + 0.03 * math.sin(t * 2)
pygame.transform.rotozoom(title_s, 0, scale)
```

**`_draw_player_celebrate(x, y)`:** Pixel art del practicante con animaciones:
- Salto: `jump = abs(math.sin(t * 3)) * 15` hace que el personaje bote.
- Brazos: `arm_x = math.sin(t * 4) * 8` agita los brazos arriba/abajo.

---

### `helpers/ai_hint.py`
**Propósito:** Fallback offline para el comodín IA (sin llamadas a API externa).

Diccionario `_HINTS` con `puzzle_id` como key y el texto de pista como valor. Al expandir el juego con más niveles, se agregan entradas aquí.

---

## Sistema de Coins y Comodines

### Economía
| Evento | Coins |
|--------|-------|
| Minijuego perfecto (sin errores, sin comodines) | +3 |
| Minijuego con 1+ errores | +1 |
| Nivel completo sin perder ninguna vida | +5 (bonus) |

### Comodines disponibles en MCQ
| Comodín | Costo | Efecto |
|---------|-------|--------|
| YouTube [YT] | -3$ | Elimina 2 opciones incorrectas al azar |
| IA [AI] | -5$ | Muestra pista textual en panel cyan |
| Cafetería [CF] | -2$ | +10 segundos al timer actual |

### Comodines en Node Connector
| Comodín | Costo | Efecto |
|---------|-------|--------|
| Cafetería [CF] | -2$ | +10 segundos al timer |

### Reglas de comodines
- Cada comodín solo puede usarse **una vez** por minijuego (`yt_used`, `ai_used`, `cafe_used`).
- Un botón de comodín no es clickeable si el jugador no tiene suficientes coins (`state.coins < cost`).
- Los botones se muestran en gris oscuro si no están disponibles.

---

## Flujo de Datos entre Módulos

```
main.py
  └─► GameManager (game.py)
        ├─ GameState (datos compartidos por referencia)
        ├─ levels[] (cargado de levels.json)
        ├─ fonts{} (dict compartido con todas las pantallas)
        │
        └─► current_screen (una instancia a la vez):
              ├─ MainMenu        → señal: start_game | quit
              ├─ Briefing        → señal: begin_minigames
              ├─ MCQ             → señal: minigame_success | minigame_fail
              ├─ NodeConnector   → señal: minigame_success | minigame_fail
              ├─ ResultScreen    → señal: continue_after_result
              ├─ GameOver        → señal: retry_level | main_menu
              └─ Victory         → señal: main_menu
```

**Patrón de referencia compartida:** `game_state` se pasa a cada pantalla/minijuego por referencia. Cuando MCQ descuenta coins (`self.state.coins -= COST_YT`), el cambio es inmediatamente visible en el HUD porque ambos apuntan al mismo objeto `GameState`.

---

## Cómo ejecutar

```bash
# Desde la carpeta del proyecto
cd "Video juego/artc-was-bashed"
py -3 main.py
```

**Requisito:** Python 3.11+ y Pygame 2.x.
```bash
py -3 -m pip install pygame
```

---

## Pendiente para versiones futuras (fuera del MVP)

Según el PRD, los siguientes elementos están fuera del alcance actual:

- **Niveles 2-5:** Agregar entradas en `levels.json` y posiblemente nuevas mecánicas en `minigames/`.
- **Cutscenes:** El sistema de `DialogBox` ya soporta texto largo; solo falta dispararlo entre niveles.
- **Audio/OST:** `pygame.mixer` está inicializado. Solo se necesitan archivos `.ogg`/`.wav` en `assets/audio/` y cargarlos en `GameManager`.
- **Sprites PNG:** La carpeta `assets/sprites/` está creada. El pixel art programático actual puede reemplazarse por `pygame.image.load()`.
- **Leaderboard local:** Requiere leer/escribir un JSON con puntajes y una pantalla adicional.
- **PyInstaller `.exe`:** `pyinstaller --onefile --windowed main.py`.

---

*Última actualización: 31/05/2026 — Sesión 1*
