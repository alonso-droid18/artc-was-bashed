"""Dialog box con efecto typewriter para briefings y NPCs."""
import pygame
from settings import *


class DialogBox:
    def __init__(self, screen: pygame.Surface, fonts: dict,
                 message: str, speaker: str = "", char_speed: int = 38):
        self.screen       = screen
        self.fonts        = fonts
        self.speaker      = speaker
        self.full_message = message
        self.char_speed   = char_speed   # chars/s
        self._chars_shown = 0.0
        self._blink       = 0.0
        self.done         = False

    # ── API pública ────────────────────────────────────────────────

    def update(self, dt: float):
        self._blink = (self._blink + dt) % 1.0
        if not self.done:
            self._chars_shown = min(
                self._chars_shown + dt * self.char_speed,
                len(self.full_message)
            )
            if self._chars_shown >= len(self.full_message):
                self.done = True

    def skip(self):
        self._chars_shown = len(self.full_message)
        self.done = True

    def draw(self, rect: pygame.Rect):
        """Dibuja el dialog box dentro de `rect`."""
        x, y, w, h = rect

        # Fondo + borde
        pygame.draw.rect(self.screen, PANEL, rect, border_radius=6)
        pygame.draw.rect(self.screen, GREEN_DK, rect, 2, border_radius=6)

        # Barra de título
        title_h = 30
        title_bar = pygame.Rect(x + 2, y + 2, w - 4, title_h)
        pygame.draw.rect(self.screen, GREEN_DIM, title_bar, border_radius=4)
        if self.speaker:
            sp = self.fonts['small'].render(f"[ {self.speaker} ] > Teams Corp v3.1", True, GOLD)
            self.screen.blit(sp, (x + 12, y + 8))

        # Texto con typewriter
        text_visible = self.full_message[:int(self._chars_shown)]
        lines = self._wrap_text(text_visible, w - 40, self.fonts['body'])

        line_h = 24
        ty = y + title_h + 10
        for line in lines:
            s = self.fonts['body'].render(line, True, GREEN)
            self.screen.blit(s, (x + 16, ty))
            ty += line_h

        # Cursor parpadeante al final
        if self.done and self._blink < 0.5:
            cx = x + 16
            if lines:
                cx += self.fonts['body'].size(lines[-1])[0] + 4
            pygame.draw.rect(self.screen, GREEN, (cx, ty - line_h + 4, 10, 18))
        elif not self.done:
            if lines:
                lw = self.fonts['body'].size(lines[-1])[0]
                cx = x + 16 + lw + 4
                pygame.draw.rect(self.screen, GREEN, (cx, ty - line_h + 4, 8, 16))

        # "SPACE para continuar" (parpadeante)
        if self.done and self._blink < 0.5:
            hint = self.fonts['small'].render("[ SPACE ] Continuar", True, GRAY_LT)
            self.screen.blit(hint, hint.get_rect(right=x + w - 14, bottom=y + h - 10))

    # ── Helpers internos ───────────────────────────────────────────

    @staticmethod
    def _wrap_text(text: str, max_w: int, font: pygame.font.Font) -> list[str]:
        words  = text.split(' ')
        lines  = []
        current = ''
        for word in words:
            test = (current + ' ' + word).strip()
            if font.size(test)[0] <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines
