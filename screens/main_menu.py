"""Pantalla de menú principal — estilo terminal de los 80s."""
import pygame
import math
from settings import *


_LINES = [
    "COMPANY INTRANET LOGIN v1.0.1",
    "WARNING: ACCESS COMPROMISED",
    "* * * * SISTEMA COMPROMETIDO — ACCESO RESTRINGIDO * * * *",
    "ALERTA: ENCRIPTADO AL 87%  .  3 VIDAS RESTANTES",
]

_MENU = [
    ("> INICIAR DESAFIO",   "start"),
    ("> CONTROLES",         "controls"),
    ("> CREDITOS",          "credits"),
    ("> SALIR",             "quit"),
]


class MainMenu:
    def __init__(self, screen: pygame.Surface, fonts: dict):
        self.screen   = screen
        self.fonts    = fonts
        self.signal   = None
        self._selected = 0
        self._blink   = 0.0
        self._time    = 0.0
        self._glitch  = 0.0
        self._show_controls = False
        self._show_credits  = False
        self._option_rects  : list[pygame.Rect] = []

    def handle_event(self, event: pygame.event.Event):
        if self._show_controls or self._show_credits:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self._show_controls = False
                self._show_credits  = False
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._selected = (self._selected - 1) % len(_MENU)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._selected = (self._selected + 1) % len(_MENU)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate(_MENU[self._selected][1])

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self._option_rects):
                if r.collidepoint(event.pos):
                    self._selected = i
                    self._activate(_MENU[i][1])

        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self._option_rects):
                if r.collidepoint(event.pos):
                    self._selected = i

    def update(self, dt: float):
        self._blink  = (self._blink + dt) % 1.0
        self._time  += dt
        self._glitch = (self._glitch + dt * 0.7) % 10.0
        self._option_rects = []   # se reconstruyen en draw
        return self.signal

    def draw(self):
        self.screen.fill(BG)

        if self._show_controls:
            self._draw_controls()
            return
        if self._show_credits:
            self._draw_credits()
            return

        self._draw_header_lines()
        self._draw_title()
        self._draw_menu()
        self._draw_footer()

    # ── Secciones ──────────────────────────────────────────────────

    def _draw_header_lines(self):
        y = 20
        for line in _LINES:
            s = self.fonts['small'].render(line, True, GREEN_DK)
            self.screen.blit(s, (30, y))
            y += 18

    def _draw_title(self):
        # Sombra/glow
        title = "ARTC WAS BASHED"
        for offset, color in [(3, GREEN_DIM), (2, GREEN_DK), (0, GREEN)]:
            s = self.fonts['title'].render(title, True, color)
            self.screen.blit(s, s.get_rect(centerx=WIDTH // 2 + offset,
                                           centery=200 + offset))

        # Subtítulo con efecto de glitch
        sub = "  Hackea la data.  Recupera tu futuro.  "
        glitch_x = int(math.sin(self._glitch * 5) * 2)
        ss = self.fonts['heading'].render(sub, True, GOLD)
        self.screen.blit(ss, ss.get_rect(centerx=WIDTH // 2 + glitch_x, centery=255))

        # Línea decorativa
        lw = 600
        lx = (WIDTH - lw) // 2
        pygame.draw.line(self.screen, GREEN_DK, (lx, 280), (lx + lw, 280), 1)

    def _draw_menu(self):
        self._option_rects = []
        start_y = 310
        for i, (label, _) in enumerate(_MENU):
            r = pygame.Rect(WIDTH // 2 - 240, start_y + i * 68, 480, 52)
            self._option_rects.append(r)
            selected = i == self._selected

            # Fondo del botón
            bg   = (22, 35, 22) if selected else (14, 14, 14)
            bord = GREEN if selected else GREEN_DIM
            pygame.draw.rect(self.screen, bg,   r, border_radius=5)
            pygame.draw.rect(self.screen, bord, r, 2, border_radius=5)

            # Texto + cursor parpadeante
            tc = GREEN if selected else GRAY
            if selected and self._blink < 0.5:
                prefix = "█ "
            else:
                prefix = "  "
            s = self.fonts['heading'].render(prefix + label, True, tc)
            self.screen.blit(s, s.get_rect(midleft=(r.x + 20, r.centery)))

    def _draw_footer(self):
        ver = self.fonts['small'].render(
            "ARTC WAS BASHED  v1.0 BETA  |  [↑↓] Navegar  [ENTER] Seleccionar",
            True, GRAY)
        self.screen.blit(ver, ver.get_rect(centerx=WIDTH // 2, bottom=HEIGHT - 14))

        # Cursor parpadeante en esquina
        if self._blink < 0.5:
            cur = self.fonts['body'].render("practicante@empresa:~$ _", True, GREEN_DK)
            self.screen.blit(cur, (30, HEIGHT - 40))

    def _draw_controls(self):
        lines = [
            "CONTROLES",
            "",
            "[↑] [↓] o [W] [S]   Navegar menu",
            "[ENTER] / [SPACE]   Seleccionar",
            "[CLICK]              Opcion con mouse",
            "",
            "En minijuegos MCQ:",
            "  Click en opcion A/B/C/D  para responder",
            "  Botones inferiores       para comodines",
            "",
            "En Node Connector:",
            "  Click en nodo SRC        para empezar",
            "  Click en nodos           para trazar ruta",
            "  RESET                    borrar ruta",
            "  SUBMIT                   enviar ruta",
            "",
            "[ Cualquier tecla o click para volver ]",
        ]
        self._draw_overlay_panel("CONTROLES", lines)

    def _draw_credits(self):
        lines = [
            "CREDITOS",
            "",
            "Diseno y Desarrollo:  Francisco Alonso Olaya Giron",
            "Motor:                Pygame 2.x (Python 3.11+)",
            "Fuente:               Consolas (sistema)",
            "Concepto:             PRD ARTC WAS BASHED v1.0",
            "",
            "Gracias por jugar!",
            "",
            "[ Cualquier tecla o click para volver ]",
        ]
        self._draw_overlay_panel("CREDITOS", lines)

    def _draw_overlay_panel(self, _title: str, lines: list[str]):
        w, h = 700, 480
        x = (WIDTH - w) // 2
        y = (HEIGHT - h) // 2
        pygame.draw.rect(self.screen, PANEL, (x, y, w, h), border_radius=8)
        pygame.draw.rect(self.screen, GREEN, (x, y, w, h), 2, border_radius=8)

        ty = y + 24
        for line in lines:
            if line == _title:
                s = self.fonts['heading'].render(line, True, GREEN)
            else:
                s = self.fonts['body'].render(line, True, GRAY_LT)
            self.screen.blit(s, (x + 30, ty))
            ty += 26

    # ── Acción ─────────────────────────────────────────────────────

    def _activate(self, action: str):
        if action == 'start':
            self.signal = {'action': 'start_game'}
        elif action == 'controls':
            self._show_controls = True
        elif action == 'credits':
            self._show_credits = True
        elif action == 'quit':
            self.signal = {'action': 'quit'}
