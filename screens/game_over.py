"""Pantalla de Game Over — carta de demanda legal."""
import pygame
import math
from settings import *


class GameOver:
    def __init__(self, screen: pygame.Surface, fonts: dict):
        self.screen   = screen
        self.fonts    = fonts
        self.signal   = None
        self._time    = 0.0
        self._stamp_t = 0.0   # timer para animación del sello
        self._stamp_shown = False
        self._btn_retry : pygame.Rect | None = None
        self._btn_menu  : pygame.Rect | None = None

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._btn_retry and self._btn_retry.collidepoint(event.pos):
                self.signal = {'action': 'retry_level'}
            elif self._btn_menu and self._btn_menu.collidepoint(event.pos):
                self.signal = {'action': 'main_menu'}
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.signal = {'action': 'retry_level'}
            elif event.key == pygame.K_ESCAPE:
                self.signal = {'action': 'main_menu'}

    def update(self, dt: float):
        self._time += dt
        if self._time > 1.2:
            self._stamp_t = min(self._stamp_t + dt * 3, 1.0)
            self._stamp_shown = True
        return self.signal

    def draw(self):
        self.screen.fill((10, 8, 8))

        # Fondo ligeramente rojo
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((60, 0, 0, 40))
        self.screen.blit(overlay, (0, 0))

        cx = WIDTH // 2

        # Título
        title = self.fonts['title'].render("DEMANDA LEGAL", True, RED)
        self.screen.blit(title, title.get_rect(centerx=cx, centery=90))

        # Carta de demanda (panel)
        pw, ph = 780, 380
        px = (WIDTH - pw) // 2
        py = 140
        pygame.draw.rect(self.screen, (230, 225, 210), (px, py, pw, ph), border_radius=4)
        pygame.draw.rect(self.screen, (180, 160, 140), (px, py, pw, ph), 3, border_radius=4)

        carta_lines = [
            "ARTC S.A.  —  DEPARTAMENTO LEGAL",
            "────────────────────────────────────────────────",
            "Estimado(a) practicante:",
            "",
            "Por la presente, la empresa ARTC S.A. le informa que",
            "su actuacion durante el incidente de seguridad del dia",
            "de hoy ha resultado en perdidas estimadas superiores a",
            "los $4,200,000 USD.",
            "",
            "De conformidad con el articulo 47-B del contrato de",
            "practicas firmado, usted es personalmente responsable.",
            "",
            "Att:  Dr. Ignacio Montoya Vargas, Esq.",
            "      Abogado Senior — ARTC S.A.",
        ]

        for i, line in enumerate(carta_lines):
            color = (60, 30, 30) if i == 0 else (40, 30, 20)
            font = self.fonts['small'] if i > 1 else self.fonts['body']
            s = font.render(line, True, color)
            self.screen.blit(s, (px + 30, py + 20 + i * 24))

        # Sello "DEMANDADO"
        if self._stamp_shown:
            alpha = min(255, int(self._stamp_t * 255))
            angle = -28 + (1 - self._stamp_t) * 40
            sx = px + pw - 180
            sy = py + ph - 150
            self._draw_stamp(sx, sy, alpha, angle)

        # Botones
        bw = 260
        gap = 30
        total = bw * 2 + gap
        bx = (WIDTH - total) // 2
        by = HEIGHT - 110

        self._btn_retry = pygame.Rect(bx, by, bw, 52)
        self._btn_menu  = pygame.Rect(bx + bw + gap, by, bw, 52)

        mx, my = pygame.mouse.get_pos()

        for btn, label, bc in [
            (self._btn_retry, "[R]  REINTENTAR NIVEL", GREEN),
            (self._btn_menu,  "[ESC]  MENU PRINCIPAL", GRAY_LT),
        ]:
            hov = btn.collidepoint(mx, my)
            bg  = (22, 35, 22) if (hov and bc == GREEN) else (22, 22, 22)
            pygame.draw.rect(self.screen, bg, btn, border_radius=6)
            pygame.draw.rect(self.screen, bc, btn, 2, border_radius=6)
            s = self.fonts['heading'].render(label, True, bc)
            self.screen.blit(s, s.get_rect(center=btn.center))

        # Footer
        f = self.fonts['small'].render(
            "TU CARRERA FINALIZO AQUI.  SEGUN EL DEPARTAMENTO LEGAL.", True, (100, 40, 40))
        self.screen.blit(f, f.get_rect(centerx=cx, bottom=HEIGHT - 12))

    def _draw_stamp(self, cx: int, cy: int, alpha: int, angle: float):
        size = 140
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        # Círculo exterior
        pygame.draw.circle(surf, (200, 30, 30, alpha), (size//2, size//2), size//2 - 4, 6)
        pygame.draw.circle(surf, (200, 30, 30, alpha), (size//2, size//2), size//2 - 16, 3)
        # Texto
        font = self.fonts['small']
        lines = ["DEMANDADO", "ARTC S.A."]
        for i, line in enumerate(lines):
            s = font.render(line, True, (200, 30, 30, alpha))
            surf.blit(s, s.get_rect(centerx=size//2, centery=size//2 - 10 + i * 22))
        rotated = pygame.transform.rotate(surf, angle)
        self.screen.blit(rotated, rotated.get_rect(center=(cx, cy)))
