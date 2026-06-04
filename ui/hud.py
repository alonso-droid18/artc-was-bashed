"""HUD persistente — vidas, timer, coins, info de nivel."""
import pygame
from settings import *


class HUD:
    def __init__(self, screen: pygame.Surface, fonts: dict, game_state):
        self.screen      = screen
        self.fonts       = fonts
        self.state       = game_state
        self.timer       = 30.0
        self.max_timer   = 30.0
        self._blink      = 0.0
        self.level_name  = ""
        self.mg_num      = 0
        self.mg_total    = 0

    def configure(self, level_name: str, mg_num: int, mg_total: int):
        self.level_name = level_name
        self.mg_num     = mg_num
        self.mg_total   = mg_total

    def set_timer(self, value: float, maximum: float):
        self.timer     = value
        self.max_timer = maximum

    def update(self, dt: float):
        self._blink = (self._blink + dt) % 1.0

    def draw(self):
        # Fondo HUD
        pygame.draw.rect(self.screen, (15, 15, 15), (0, 0, WIDTH, HUD_H))
        pygame.draw.line(self.screen, GREEN_DK, (0, HUD_H - 1), (WIDTH, HUD_H - 1), 2)

        cy = HUD_H // 2

        # ── VIDAS (izquierda) ───────────────────────────────────────
        lbl = self.fonts['small'].render("ADVERTENCIAS RRHH:", True, GRAY)
        self.screen.blit(lbl, (18, cy - 22))

        for i in range(MAX_LIVES):
            ix = 18 + i * 54
            iy = cy - 4
            alive = i < self.state.lives
            color  = RED  if alive else (35, 35, 35)
            border = RED_DK if alive else (28, 28, 28)
            pygame.draw.rect(self.screen, color,  (ix, iy, 40, 24), border_radius=4)
            pygame.draw.rect(self.screen, border, (ix, iy, 40, 24), 2, border_radius=4)
            sym = self.fonts['body'].render("!", True, WHITE if alive else (50, 50, 50))
            self.screen.blit(sym, sym.get_rect(center=(ix + 20, iy + 12)))

        # ── NIVEL / MINIJUEGO (centro) ──────────────────────────────
        if self.level_name:
            info = f"NIV.1 — {self.level_name}   [{self.mg_num}/{self.mg_total}]"
            s = self.fonts['hud'].render(info, True, GREEN)
            self.screen.blit(s, s.get_rect(centerx=WIDTH // 2, centery=cy))

        # ── TIMER (derecha-centro) ───────────────────────────────────
        t = max(0, self.timer)
        tc = GREEN if t > 10 else RED
        ts = self.fonts['heading'].render(f"{int(t):02d}s", True, tc)
        self.screen.blit(ts, ts.get_rect(right=WIDTH - 210, centery=cy - 6))

        # Barra de timer
        bx, by, bw, bh = WIDTH - 210, cy + 12, 130, 8
        ratio = max(0, t / self.max_timer) if self.max_timer > 0 else 0
        pygame.draw.rect(self.screen, (35, 35, 35), (bx, by, bw, bh), border_radius=3)
        if ratio > 0:
            bar_color = GREEN if ratio > 0.33 else RED
            pygame.draw.rect(self.screen, bar_color,
                             (bx, by, int(bw * ratio), bh), border_radius=3)

        # ── COINS (extremo derecho) ──────────────────────────────────
        cs = self.fonts['heading'].render(f"$ {self.state.coins:02d}", True, GOLD)
        self.screen.blit(cs, cs.get_rect(right=WIDTH - 20, centery=cy))
