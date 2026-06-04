"""Global constants — ARTC WAS BASHED."""

WIDTH  = 1280
HEIGHT = 720
FPS    = 60
TITLE  = "ARTC WAS BASHED"

# ── Paleta terminal ───────────────────────────────────────────────
BLACK      = (13,  13,  13)
BG         = (13,  13,  13)
PANEL      = (20,  20,  20)
PANEL_DK   = (14,  14,  14)
GREEN      = (0,   255, 65)
GREEN_DK   = (0,   160, 40)
GREEN_DIM  = (0,   50,  12)
RED        = (255, 45,  45)
RED_DK     = (130, 18,  18)
GOLD       = (255, 215, 0)
WHITE      = (255, 255, 255)
GRAY       = (70,  70,  70)
GRAY_LT    = (130, 130, 130)
CYAN       = (0,   200, 210)

# ── Estados del juego ─────────────────────────────────────────────
S_MENU     = "menu"
S_BRIEFING = "briefing"
S_PLAYING  = "playing"
S_RESULT   = "result"
S_GAMEOVER = "gameover"
S_VICTORY  = "victory"

# ── Config del jugador ────────────────────────────────────────────
MAX_LIVES      = 3
INIT_COINS     = 0
COINS_PERFECT  = 3
COINS_ERROR    = 1
COINS_BONUS    = 5

COST_YT   = 3
COST_AI   = 5
COST_CAFE = 2

# ── UI ────────────────────────────────────────────────────────────
HUD_H    = 80
GAME_TOP = HUD_H
GAME_H   = HEIGHT - HUD_H   # 640

# ── Timings ───────────────────────────────────────────────────────
FEEDBACK_T = 1.6   # segundos para el flash de feedback
BLINK_T    = 0.5

# ── Node connector ────────────────────────────────────────────────
NODE_R = 30
