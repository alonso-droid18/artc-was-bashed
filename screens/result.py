"""Pantalla de resultado — tras cada minijuego."""
import pygame
from settings import *


class ResultScreen:
    def __init__(self, screen: pygame.Surface, fonts: dict,
                 game_state, won: bool, coins_earned: int):
        self.screen      = screen
        self.fonts       = fonts
        self.state       = game_state
        self.won         = won
        self.coins_earned = coins_earned
        self.signal      = None
        self._timer      = 0.0
        self._btn        : pygame.Rect | None = None

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
            self.signal = {'action': 'continue_after_result'}
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._btn and self._btn.collidepoint(event.pos):
                self.signal = {'action': 'continue_after_result'}

    def update(self, dt: float):
        self._timer += dt
        # Auto-advance si han pasado 2 s
        if self._timer > 2.5:
            self.signal = {'action': 'continue_after_result'}
        return self.signal

    def draw(self):
        self.screen.fill(BG)

        # Franja de color
        color = (0, 120, 30) if self.won else (120, 20, 20)
        pygame.draw.rect(self.screen, color, (0, 0, WIDTH, 8))
        pygame.draw.rect(self.screen, color, (0, HEIGHT - 8, WIDTH, 8))

        cx = WIDTH // 2

        # Resultado principal
        if self.won:
            main_text = "MINIJUEGO SUPERADO"
            main_color = GREEN
        else:
            main_text = "FALLO DETECTADO"
            main_color = RED

        s = self.fonts['title'].render(main_text, True, main_color)
        self.screen.blit(s, s.get_rect(centerx=cx, centery=200))

        # Detalles
        details = [
            (f"Coins ganados:    +{self.coins_earned}",  GOLD),
            (f"Vidas restantes:  {self.state.lives}/{MAX_LIVES}", GREEN if self.state.lives > 1 else RED),
            (f"Coins totales:    {self.state.coins}", GOLD),
        ]
        for i, (text, color_t) in enumerate(details):
            ds = self.fonts['heading'].render(text, True, color_t)
            self.screen.blit(ds, ds.get_rect(centerx=cx, centery=310 + i * 52))

        # Mensaje motivacional del jefe
        if self.won:
            boss_msg = '"Bien... supongo. Sigue. No celebres, que aun no terminas." — Jefe'
        else:
            boss_msg = '"PRACTICANTE. UNA ADVERTENCIA MAS. No te lo voy a repetir." — Jefe'

        bm = self.fonts['body'].render(boss_msg, True, GRAY_LT)
        self.screen.blit(bm, bm.get_rect(centerx=cx, centery=490))

        # Botón continuar
        self._btn = pygame.Rect(cx - 160, 560, 320, 50)
        mx, my = pygame.mouse.get_pos()
        hover = self._btn.collidepoint(mx, my)
        pygame.draw.rect(self.screen, (25, 40, 25) if hover else (16, 22, 16),
                         self._btn, border_radius=6)
        pygame.draw.rect(self.screen, GREEN if hover else GREEN_DK, self._btn, 2, border_radius=6)
        bs = self.fonts['heading'].render("[ CONTINUAR ]", True, GREEN if hover else GREEN_DK)
        self.screen.blit(bs, bs.get_rect(center=self._btn.center))

        # Auto-advance hint
        wait = max(0, 2.5 - self._timer)
        if wait > 0:
            ws = self.fonts['small'].render(
                f"Avanzando automaticamente en {wait:.1f}s...", True, GRAY)
            self.screen.blit(ws, ws.get_rect(centerx=cx, bottom=HEIGHT - 16))
