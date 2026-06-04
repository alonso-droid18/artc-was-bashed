"""Controlador principal del juego — state machine y GameState."""
import pygame
import json
import os
import sys
from settings import *


class GameState:
    """Estado mutable compartido entre todas las pantallas."""
    def __init__(self):
        self.lives                 = MAX_LIVES
        self.coins                 = INIT_COINS
        self.current_level         = 0
        self.current_minigame      = 0
        self.errors_this_minigame  = 0

    def reset_for_level(self):
        self.current_minigame     = 0
        self.errors_this_minigame = 0

    def reset_for_minigame(self):
        self.errors_this_minigame = 0


class GameManager:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.state  = GameState()

        # Datos de niveles
        data_path = os.path.join(os.path.dirname(__file__), 'data', 'levels.json')
        with open(data_path, 'r', encoding='utf-8') as f:
            self.levels: list[dict] = json.load(f)['levels']

        # Fonts cacheados
        self.fonts = self._load_fonts()

        # Scanlines overlay
        self.scanlines = self._make_scanlines()

        # Pantalla actual
        self.current_screen = None
        self._switch_to(S_MENU)

    # ── Ciclo principal ────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event):
        if self.current_screen:
            self.current_screen.handle_event(event)

    def update(self, dt: float):
        if not self.current_screen:
            return
        signal = self.current_screen.update(dt)
        if signal:
            self._process_signal(signal)

    def draw(self):
        if self.current_screen:
            self.current_screen.draw()
        self.screen.blit(self.scanlines, (0, 0))

    # ── Señales / transiciones ─────────────────────────────────────

    def _process_signal(self, signal: dict):
        action = signal.get('action')

        if action == 'start_game':
            self.state = GameState()
            self._switch_to(S_BRIEFING)

        elif action == 'begin_minigames':
            self.state.reset_for_level()
            self._switch_to(S_PLAYING)

        elif action == 'minigame_success':
            errors = signal.get('errors', 0)
            coins  = COINS_PERFECT if errors == 0 else COINS_ERROR
            self.state.coins += coins
            self._switch_to(S_RESULT, won=True, coins_earned=coins)

        elif action == 'minigame_fail':
            self.state.lives -= 1
            if self.state.lives <= 0:
                self._switch_to(S_GAMEOVER)
            else:
                self._switch_to(S_RESULT, won=False, coins_earned=0)

        elif action == 'continue_after_result':
            level = self.levels[self.state.current_level]
            self.state.current_minigame += 1
            if self.state.current_minigame >= len(level['minigames']):
                # Bonus por completar nivel sin morir
                if self.state.lives == MAX_LIVES:
                    self.state.coins += COINS_BONUS
                self._switch_to(S_VICTORY)
            else:
                self._switch_to(S_PLAYING)

        elif action == 'retry_level':
            self.state.lives         = MAX_LIVES
            self.state.coins         = INIT_COINS
            self.state.reset_for_level()
            self._switch_to(S_BRIEFING)

        elif action == 'main_menu':
            self._switch_to(S_MENU)

        elif action == 'quit':
            pygame.quit()
            sys.exit()

    # ── Construcción de pantallas ──────────────────────────────────

    def _switch_to(self, state: str, **kwargs):
        from screens.main_menu      import MainMenu
        from screens.briefing       import Briefing
        from screens.result         import ResultScreen
        from screens.game_over      import GameOver
        from screens.victory        import Victory
        from minigames.mcq          import MCQ
        from minigames.node_connector import NodeConnector

        level     = self.levels[self.state.current_level]
        lv_name   = level['name']
        mg_total  = len(level['minigames'])

        if state == S_MENU:
            self.current_screen = MainMenu(self.screen, self.fonts)

        elif state == S_BRIEFING:
            self.current_screen = Briefing(
                self.screen, self.fonts, level['briefing'], lv_name)

        elif state == S_PLAYING:
            self.state.reset_for_minigame()
            mg_data = level['minigames'][self.state.current_minigame]
            if mg_data['type'] == 'mcq':
                self.current_screen = MCQ(
                    self.screen, self.fonts, mg_data, self.state, lv_name, mg_total)
            elif mg_data['type'] == 'node_connector':
                self.current_screen = NodeConnector(
                    self.screen, self.fonts, mg_data, self.state, lv_name, mg_total)

        elif state == S_RESULT:
            self.current_screen = ResultScreen(
                self.screen, self.fonts, self.state,
                kwargs.get('won', False), kwargs.get('coins_earned', 0))

        elif state == S_GAMEOVER:
            self.current_screen = GameOver(self.screen, self.fonts)

        elif state == S_VICTORY:
            self.current_screen = Victory(self.screen, self.fonts, self.state)

    # ── Helpers ────────────────────────────────────────────────────

    @staticmethod
    def _load_fonts() -> dict:
        def sysf(name: str, size: int, bold: bool = False) -> pygame.font.Font:
            return pygame.font.SysFont(name, size, bold=bold)

        # Intentar consolas (Windows), fallback courier
        mono = 'consolas'
        return {
            'title':   sysf(mono, 46, bold=True),
            'heading': sysf(mono, 26, bold=True),
            'body':    sysf(mono, 19),
            'code':    sysf(mono, 17),
            'small':   sysf(mono, 14),
            'hud':     sysf(mono, 21, bold=True),
        }

    @staticmethod
    def _make_scanlines() -> pygame.Surface:
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(0, HEIGHT, 2):
            pygame.draw.line(surf, (0, 0, 0, 35), (0, y), (WIDTH, y))
        return surf
