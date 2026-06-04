"""Pantalla de victoria — Nivel 1 completado."""
import pygame
import random
import math
from settings import *


class Victory:
    def __init__(self, screen: pygame.Surface, fonts: dict, game_state):
        self.screen  = screen
        self.fonts   = fonts
        self.state   = game_state
        self.signal  = None
        self._time   = 0.0
        self._particles: list[dict] = self._spawn_particles()
        self._btn    : pygame.Rect | None = None

    # ── Partículas confetti verde ───────────────────────────────────

    @staticmethod
    def _spawn_particles() -> list[dict]:
        particles = []
        for _ in range(80):
            particles.append({
                'x': random.randint(0, WIDTH),
                'y': random.randint(-HEIGHT, 0),
                'vx': random.uniform(-60, 60),
                'vy': random.uniform(60, 200),
                'size': random.randint(4, 12),
                'color': random.choice([GREEN, GOLD, GREEN_DK, WHITE]),
                'rot': random.uniform(0, 360),
                'rot_v': random.uniform(-180, 180),
            })
        return particles

    # ── Ciclo principal ────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._btn and self._btn.collidepoint(event.pos):
                self.signal = {'action': 'main_menu'}
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.signal = {'action': 'main_menu'}

    def update(self, dt: float):
        self._time += dt
        for p in self._particles:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['rot'] = (p['rot'] + p['rot_v'] * dt) % 360
            if p['y'] > HEIGHT + 20:
                p['y'] = random.randint(-40, -10)
                p['x'] = random.randint(0, WIDTH)
        return self.signal

    def draw(self):
        self.screen.fill(BG)

        # Partículas de confetti
        for p in self._particles:
            s = pygame.Surface((p['size'], p['size']), pygame.SRCALPHA)
            s.fill((*p['color'], 200))
            rotated = pygame.transform.rotate(s, p['rot'])
            self.screen.blit(rotated, (int(p['x']), int(p['y'])))

        cx = WIDTH // 2
        t = self._time

        # Título principal
        scale = 1.0 + 0.03 * math.sin(t * 2)
        title_s = self.fonts['title'].render("NIVEL 1  COMPLETADO", True, GREEN)
        scaled  = pygame.transform.rotozoom(title_s, 0, scale)
        self.screen.blit(scaled, scaled.get_rect(centerx=cx, centery=140))

        # Subtítulo
        sub = self.fonts['heading'].render(
            "La data fue recuperada.  El jefe sigue en el campo de golf.", True, GOLD)
        self.screen.blit(sub, sub.get_rect(centerx=cx, centery=200))

        pygame.draw.line(self.screen, GREEN_DK,
                         (cx - 350, 230), (cx + 350, 230), 1)

        # Stats
        stats = [
            ("Minijuegos completados", "3 / 3",       GREEN),
            ("Advertencias recibidas", f"{MAX_LIVES - self.state.lives} / {MAX_LIVES}",
             GREEN if self.state.lives == MAX_LIVES else GOLD),
            ("Coins ganados",          f"{self.state.coins}", GOLD),
        ]
        for i, (label, value, vc) in enumerate(stats):
            lx = cx - 260
            vx = cx + 100
            ly = 270 + i * 58

            ls = self.fonts['body'].render(label + ":", True, GRAY_LT)
            vs = self.fonts['heading'].render(value, True, vc)
            self.screen.blit(ls, (lx, ly))
            self.screen.blit(vs, (vx, ly - 2))
            pygame.draw.line(self.screen, GREEN_DIM,
                             (lx, ly + 28), (lx + 520, ly + 28), 1)

        # Mensaje del jefe
        jefe_msg = '"Mmmm... no esta tan mal. PERO NO TE SUBAS EL SUELDO EN LA CABEZA."  — Jefe'
        jm = self.fonts['body'].render(jefe_msg, True, GRAY_LT)
        self.screen.blit(jm, jm.get_rect(centerx=cx, centery=490))

        # Practicante celebrando (pixel art simple)
        self._draw_player_celebrate(cx - 420, 260)

        # Botón menú principal
        self._btn = pygame.Rect(cx - 200, HEIGHT - 110, 400, 54)
        mx, my = pygame.mouse.get_pos()
        hov = self._btn.collidepoint(mx, my)
        pygame.draw.rect(self.screen, (20, 45, 20) if hov else (14, 28, 14),
                         self._btn, border_radius=6)
        pygame.draw.rect(self.screen, GREEN if hov else GREEN_DK, self._btn, 2, border_radius=6)
        bs = self.fonts['heading'].render("[ MENU PRINCIPAL ]", True, GREEN if hov else GREEN_DK)
        self.screen.blit(bs, bs.get_rect(center=self._btn.center))

        hint = self.fonts['small'].render(
            "[SPACE / ENTER] para volver al menu", True, GRAY)
        self.screen.blit(hint, hint.get_rect(centerx=cx, bottom=HEIGHT - 12))

    def _draw_player_celebrate(self, x: int, y: int):
        """Pixel art simple del practicante celebrando."""
        t = self._time
        # Cuerpo saltando
        jump = int(abs(math.sin(t * 3)) * 15)
        yy = y - jump

        # Cabeza
        pygame.draw.ellipse(self.screen, (210, 175, 125), (x + 16, yy, 56, 56))
        # Gafas
        pygame.draw.rect(self.screen, (40, 40, 80), (x + 22, yy + 20, 16, 12), border_radius=2)
        pygame.draw.rect(self.screen, (40, 40, 80), (x + 46, yy + 20, 16, 12), border_radius=2)
        pygame.draw.line(self.screen, (80, 80, 100), (x + 38, yy + 26), (x + 46, yy + 26), 2)
        # Boca sonriente
        pygame.draw.arc(self.screen, (180, 100, 100),
                        pygame.Rect(x + 28, yy + 36, 32, 16), math.pi, 2 * math.pi, 3)
        # Cuerpo
        pygame.draw.rect(self.screen, (80, 100, 160), (x + 20, yy + 56, 48, 60), border_radius=4)
        # Brazos arriba
        arm_x = int(math.sin(t * 4) * 8)
        pygame.draw.line(self.screen, (80, 100, 160),
                         (x + 20, yy + 62), (x + 4 - arm_x, yy + 36), 6)
        pygame.draw.line(self.screen, (80, 100, 160),
                         (x + 68, yy + 62), (x + 84 + arm_x, yy + 36), 6)
        # Piernas
        pygame.draw.rect(self.screen, (60, 60, 80), (x + 20, yy + 116, 18, 30), border_radius=3)
        pygame.draw.rect(self.screen, (60, 60, 80), (x + 50, yy + 116, 18, 30), border_radius=3)
        # Etiqueta
        lb = self.fonts['small'].render("PRACTICANTE", True, GREEN)
        self.screen.blit(lb, lb.get_rect(centerx=x + 44, top=yy + 152))
