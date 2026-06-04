"""Minijuego MCQ — Multiple Choice Questions sobre código."""
import pygame
import random
from settings import *
from ui.hud import HUD


class MCQ:
    def __init__(self, screen: pygame.Surface, fonts: dict,
                 data: dict, game_state, level_name: str, mg_total: int):
        self.screen     = screen
        self.fonts      = fonts
        self.data       = data
        self.state      = game_state
        self.signal     = None

        # Timer
        self.timer      = float(data['time'])
        self.max_timer  = float(data['time'])

        # Respuesta
        self.answered       = False
        self.selected       = -1
        self.correct        = data['correct']
        self.feedback       = ''        # 'correct'|'wrong'|'timeout'
        self.feedback_timer = 0.0

        # Comodines
        self.yt_used   = False
        self.ai_used   = False
        self.cafe_used = False
        self.eliminated: set[int] = set()
        self.ai_text   = ''
        self.show_ai   = False

        # HUD
        self.hud = HUD(screen, fonts, game_state)
        self.hud.configure(level_name, game_state.current_minigame + 1, mg_total)
        self.hud.set_timer(self.timer, self.max_timer)

        # Rects (se calculan en draw)
        self.option_rects   : list[pygame.Rect] = []
        self.wc_rects       : dict[str, pygame.Rect] = {}
        self._layout_done   = False

    # ── Eventos ────────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event):
        if self.answered:
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        pos = event.pos

        for i, r in enumerate(self.option_rects):
            if r.collidepoint(pos) and i not in self.eliminated:
                self._pick(i)
                return

        if not self.answered:
            if 'yt' in self.wc_rects and self.wc_rects['yt'].collidepoint(pos):
                self._use_yt()
            elif 'ai' in self.wc_rects and self.wc_rects['ai'].collidepoint(pos):
                self._use_ai()
            elif 'cafe' in self.wc_rects and self.wc_rects['cafe'].collidepoint(pos):
                self._use_cafe()

    # ── Actualización ──────────────────────────────────────────────

    def update(self, dt: float):
        self.hud.update(dt)

        if self.answered:
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                if self.feedback == 'correct':
                    self.signal = {'action': 'minigame_success',
                                   'errors': self.state.errors_this_minigame}
                elif self.state.lives <= 0:
                    self.signal = {'action': 'minigame_fail'}   # game over
                else:
                    self._retry()   # vidas restantes → reintentar misma pregunta
            return self.signal

        self.timer -= dt
        self.hud.set_timer(self.timer, self.max_timer)

        if self.timer <= 0:
            self.timer = 0
            self.state.errors_this_minigame += 1
            self.state.lives = max(0, self.state.lives - 1)
            self._trigger_feedback('timeout')

        return None

    # ── Dibujo ─────────────────────────────────────────────────────

    def draw(self):
        self.screen.fill(BG)

        px = 50
        py = GAME_TOP + 14
        pw = WIDTH - 100

        self._draw_code_panel(px, py, pw)

        q_y = py + self._code_panel_h() + 16
        self._draw_question(px, q_y, pw)

        opt_y = q_y + 44
        self._draw_options(px, opt_y, pw)

        wc_y = opt_y + 2 * 64 + 16
        self._draw_wildcards(px, wc_y, pw)

        if self.show_ai:
            hint_y = wc_y + 50
            self._draw_ai_hint(px, hint_y, pw)

        if self.answered:
            self._draw_feedback_overlay()

        self.hud.draw()

    # ── Helpers privados ───────────────────────────────────────────

    def _code_panel_h(self) -> int:
        lines = len(self.data['code_lines'])
        return 36 + lines * 21 + 12

    def _draw_code_panel(self, x, y, w):
        h = self._code_panel_h()
        pygame.draw.rect(self.screen, PANEL_DK, (x, y, w, h), border_radius=5)
        pygame.draw.rect(self.screen, GREEN_DK,  (x, y, w, h), 2, border_radius=5)

        # Barra de título
        bar = pygame.Rect(x + 2, y + 2, w - 4, 28)
        pygame.draw.rect(self.screen, GREEN_DIM, bar, border_radius=4)
        title = self.fonts['body'].render(
            f"  TERMINAL — {self.data['title']}", True, GREEN)
        self.screen.blit(title, (x + 10, y + 6))

        # Líneas de código
        for i, line in enumerate(self.data['code_lines']):
            cy_line = y + 36 + i * 21
            # Número de línea
            ln = self.fonts['small'].render(f"{i+1:2d}", True, GRAY)
            self.screen.blit(ln, (x + 12, cy_line))
            # Código
            color = GREEN if line.strip() else GRAY
            if line.strip().startswith('#'):
                color = GRAY_LT
            code_s = self.fonts['code'].render(line, True, color)
            self.screen.blit(code_s, (x + 46, cy_line))

    def _draw_question(self, x, y, w):
        q = f"> {self.data['description']}"
        s = self.fonts['heading'].render(q, True, WHITE)
        self.screen.blit(s, (x, y))

    def _draw_options(self, x, y, w):
        opt_w = (w - 16) // 2
        opt_h = 54
        gap   = 14
        self.option_rects = []
        mx, my = pygame.mouse.get_pos()

        for i, opt_text in enumerate(self.data['options']):
            col = i % 2
            row = i // 2
            ox  = x + col * (opt_w + 16)
            oy  = y + row * (opt_h + gap)
            r   = pygame.Rect(ox, oy, opt_w, opt_h)
            self.option_rects.append(r)

            elim  = i in self.eliminated
            hover = r.collidepoint(mx, my) and not self.answered and not elim

            if elim:
                bg, bord, tc = (16, 16, 16), (40, 40, 40), (55, 55, 55)
            elif self.answered and self.feedback == 'correct' and i == self.correct:
                bg, bord, tc = (0, 55, 15), GREEN, GREEN
            elif self.answered and i == self.selected:
                bg, bord, tc = (55, 10, 10), RED, RED
            elif hover:
                bg, bord, tc = (32, 32, 32), GREEN, GREEN
            else:
                bg, bord, tc = (22, 22, 22), GRAY, GRAY_LT

            pygame.draw.rect(self.screen, bg,   r, border_radius=5)
            pygame.draw.rect(self.screen, bord, r, 2, border_radius=5)
            ts = self.fonts['body'].render(opt_text, True, tc)
            self.screen.blit(ts, (ox + 14, oy + 15))

    def _draw_wildcards(self, x, y, w):
        wcs = [
            ('yt',   f"[YT] Tutorial -${COST_YT}",  self.yt_used,   COST_YT),
            ('ai',   f"[AI] Hint IA  -${COST_AI}",  self.ai_used,   COST_AI),
            ('cafe', f"[CF] +10s     -${COST_CAFE}", self.cafe_used, COST_CAFE),
        ]
        bw = w // 3 - 10
        self.wc_rects = {}
        mx, my = pygame.mouse.get_pos()

        for idx, (key, label, used, cost) in enumerate(wcs):
            bx = x + idx * (bw + 14)
            r  = pygame.Rect(bx, y, bw, 36)
            self.wc_rects[key] = r

            can = self.state.coins >= cost and not used and not self.answered
            hover = r.collidepoint(mx, my) and can

            if used:
                bg, bord, tc = (14, 14, 14), (35, 35, 35), (50, 50, 50)
            elif not can:
                bg, bord, tc = (14, 14, 14), (35, 35, 35), (55, 55, 55)
            elif hover:
                bg, bord, tc = (30, 28, 10), GOLD, GOLD
            else:
                bg, bord, tc = (20, 20, 14), GREEN_DK, GRAY_LT

            pygame.draw.rect(self.screen, bg,   r, border_radius=4)
            pygame.draw.rect(self.screen, bord, r, 1, border_radius=4)
            s = self.fonts['small'].render(label, True, tc)
            self.screen.blit(s, s.get_rect(center=r.center))

    def _draw_ai_hint(self, x, y, w):
        r = pygame.Rect(x, y, w, 38)
        pygame.draw.rect(self.screen, (12, 24, 24), r, border_radius=4)
        pygame.draw.rect(self.screen, CYAN, r, 1, border_radius=4)
        s = self.fonts['body'].render(f"IA > {self.ai_text}", True, CYAN)
        self.screen.blit(s, (x + 12, y + 9))

    def _draw_feedback_overlay(self):
        if self.feedback == 'correct':
            color = (0, 180, 50)
            msg   = "CORRECTO  +"
        elif self.feedback == 'wrong':
            color = (200, 30, 30)
            msg   = f"INCORRECTO  —  {self.state.lives} advertencia(s) restante(s)"
        else:
            color = (200, 100, 0)
            msg   = f"TIEMPO AGOTADO  —  {self.state.lives} advertencia(s) restante(s)"

        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((*color, 70))
        self.screen.blit(ov, (0, 0))

        s = self.fonts['title'].render(msg, True, WHITE)
        self.screen.blit(s, s.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    # ── Comodines ──────────────────────────────────────────────────

    def _pick(self, idx: int):
        self.selected = idx
        if idx == self.correct:
            self._trigger_feedback('correct')
        else:
            self.state.errors_this_minigame += 1
            self.state.lives = max(0, self.state.lives - 1)
            self._trigger_feedback('wrong')

    def _trigger_feedback(self, kind: str):
        self.answered       = True
        self.feedback       = kind
        self.feedback_timer = FEEDBACK_T

    def _retry(self):
        """Mantiene misma pregunta y timer donde quedó. Solo limpia la selección."""
        self.answered       = False
        self.selected       = -1
        self.feedback       = ''
        self.feedback_timer = 0.0
        # timer NO se reinicia — sigue desde donde pausó

    def _use_yt(self):
        if self.yt_used or self.state.coins < COST_YT:
            return
        self.state.coins -= COST_YT
        self.yt_used = True
        wrong = [i for i in range(4) if i != self.correct and i not in self.eliminated]
        self.eliminated |= set(random.sample(wrong, min(2, len(wrong))))

    def _use_ai(self):
        if self.ai_used or self.state.coins < COST_AI:
            return
        self.state.coins -= COST_AI
        self.ai_used = True
        self.ai_text = self.data.get('hint_ai', 'Sin pista disponible.')
        self.show_ai = True

    def _use_cafe(self):
        if self.cafe_used or self.state.coins < COST_CAFE:
            return
        self.state.coins -= COST_CAFE
        self.cafe_used = True
        self.timer = min(self.timer + 10, self.max_timer + 10)
        self.hud.set_timer(self.timer, self.max_timer)
