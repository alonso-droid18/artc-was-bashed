"""Pantalla de briefing — el jefe manda mensaje antes de cada nivel."""
import pygame
from settings import *
from ui.dialog_box import DialogBox


class Briefing:
    def __init__(self, screen: pygame.Surface, fonts: dict,
                 message: str, level_name: str):
        self.screen     = screen
        self.fonts      = fonts
        self.level_name = level_name
        self.signal     = None
        self._time      = 0.0
        self._dialog    = DialogBox(screen, fonts, message, "Jefe (Teams Corp v3.1)")
        self._ready     = False   # True cuando typewriter termina

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
            if not self._dialog.done:
                self._dialog.skip()
            else:
                self.signal = {'action': 'begin_minigames'}

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self._dialog.done:
                self._dialog.skip()
            else:
                self.signal = {'action': 'begin_minigames'}

    def update(self, dt: float):
        self._time += dt
        self._dialog.update(dt)
        return self.signal

    def draw(self):
        self.screen.fill(BG)

        # ── Encabezado ─────────────────────────────────────────────
        header = self.fonts['heading'].render(
            f"NIVEL 1 — {self.level_name.upper()}  |  BRIEFING DEL JEFE",
            True, GREEN_DK)
        self.screen.blit(header, (40, 22))
        pygame.draw.line(self.screen, GREEN_DK, (40, 58), (WIDTH - 40, 58), 1)

        # ── Avatar del jefe (pixel art simple) ─────────────────────
        ax, ay = 80, 120
        self._draw_boss(ax, ay)

        # ── Dialog box ─────────────────────────────────────────────
        db_rect = pygame.Rect(220, 110, WIDTH - 280, 320)
        self._dialog.draw(db_rect)

        # ── Info inferior ──────────────────────────────────────────
        pygame.draw.line(self.screen, GREEN_DIM, (40, HEIGHT - 90), (WIDTH - 40, HEIGHT - 90), 1)

        objectives = [
            "OBJETIVO NIVEL 1:  Supera los 3 minijuegos de seguridad para desencriptar la data.",
            "VIDAS:  3 Advertencias de RRHH.  Si llegas a 0 → demanda legal.",
            "COMODINES:  [YT] -3$  elimina 2 opciones  |  [AI] -5$  da pista  |  [CF] -2$  +10 segundos",
        ]
        for i, line in enumerate(objectives):
            s = self.fonts['small'].render(line, True, GRAY_LT)
            self.screen.blit(s, (40, HEIGHT - 82 + i * 22))

        # Prompt de continuar
        if self._dialog.done:
            prompt = self.fonts['body'].render("[ SPACE o CLICK ] — Comenzar minijuegos", True, GREEN)
            self.screen.blit(prompt, prompt.get_rect(centerx=WIDTH // 2, bottom=HEIGHT - 14))

    def _draw_boss(self, x: int, y: int):
        """Pixel art mínimo del jefe."""
        # Cabeza
        pygame.draw.ellipse(self.screen, (220, 180, 130), (x, y, 64, 64))
        # Pelo
        pygame.draw.rect(self.screen, (60, 40, 20), (x + 4, y, 56, 20), border_radius=6)
        # Ojos enojados
        pygame.draw.rect(self.screen, (30, 20, 20), (x + 14, y + 22, 14, 10), border_radius=2)
        pygame.draw.rect(self.screen, (30, 20, 20), (x + 38, y + 22, 14, 10), border_radius=2)
        pygame.draw.rect(self.screen, RED, (x + 17, y + 25, 8, 5))
        pygame.draw.rect(self.screen, RED, (x + 41, y + 25, 8, 5))
        # Boca tensa
        pygame.draw.rect(self.screen, (120, 60, 60), (x + 20, y + 46, 26, 8), border_radius=3)
        # Cuerpo con corbata
        pygame.draw.rect(self.screen, (60, 60, 80), (x + 8, y + 64, 50, 60), border_radius=4)
        pygame.draw.polygon(self.screen, RED,
                            [(x+32, y+64), (x+26, y+80), (x+32, y+116), (x+38, y+80)])
        # Etiqueta "JEFE"
        lb = self.fonts['small'].render("JEFE", True, GOLD)
        self.screen.blit(lb, lb.get_rect(centerx=x + 32, top=y + 130))
