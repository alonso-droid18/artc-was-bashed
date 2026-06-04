"""Minijuego Node Connector — traza ruta en la red evitando nodos infectados."""
import pygame
import math
from settings import *
from ui.hud import HUD


class NodeConnector:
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

        # Nodos y conexiones
        self.nodes       = data['nodes']          # list of dicts
        self.connections = data['connections']    # list of [a, b]
        self._adj        = self._build_adj()

        # Ruta actual del jugador
        self.path : list[int] = []

        # Estado del juego
        self.answered       = False
        self.feedback       = ''
        self.feedback_timer = 0.0
        self._pulse         = 0.0   # para animación infectados

        # Wildcard cafetería (único aplicable a nodes)
        self.cafe_used = False

        # HUD
        self.hud = HUD(screen, fonts, game_state)
        self.hud.configure(level_name, game_state.current_minigame + 1, mg_total)
        self.hud.set_timer(self.timer, self.max_timer)

        # Botones
        self.btn_reset : pygame.Rect | None = None
        self.btn_submit: pygame.Rect | None = None
        self.btn_cafe  : pygame.Rect | None = None

    # ── Grafo ──────────────────────────────────────────────────────

    def _build_adj(self) -> dict[int, set[int]]:
        adj: dict[int, set[int]] = {n['id']: set() for n in self.nodes}
        for a, b in self.connections:
            adj[a].add(b)
            adj[b].add(a)
        return adj

    def _are_connected(self, a: int, b: int) -> bool:
        return b in self._adj.get(a, set())

    # ── Eventos ────────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event):
        if self.answered:
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        pos = event.pos

        # Botón RESET
        if self.btn_reset and self.btn_reset.collidepoint(pos):
            self.path = []
            return

        # Botón SUBMIT
        if self.btn_submit and self.btn_submit.collidepoint(pos):
            self._submit()
            return

        # Botón cafetería
        if self.btn_cafe and self.btn_cafe.collidepoint(pos):
            self._use_cafe()
            return

        # Click en nodo
        clicked = self._node_at(pos)
        if clicked is None:
            return
        self._handle_node_click(clicked)

    def _node_at(self, pos) -> int | None:
        px, py = pos
        for n in self.nodes:
            nx, ny = n['x'], n['y']
            if math.hypot(px - nx, py - ny) <= NODE_R + 6:
                return n['id']
        return None

    def _handle_node_click(self, nid: int):
        node = self.nodes[nid]

        # Inicio: debe ser el source
        if not self.path:
            if node['type'] == 'source':
                self.path.append(nid)
            return

        last = self.path[-1]

        # No repetir nodo ya en path
        if nid in self.path:
            return

        # Debe ser adyacente al último
        if not self._are_connected(last, nid):
            return

        # Nodo infectado → pierde vida y reinicia ruta
        if node['type'] == 'infected':
            self.state.errors_this_minigame += 1
            self.state.lives = max(0, self.state.lives - 1)
            self._trigger_feedback('wrong')
            return

        self.path.append(nid)

        # Auto-submit si llega al destino
        if node['type'] == 'destination':
            self._submit()

    def _submit(self):
        if not self.path:
            return
        first = self.path[0]
        last  = self.path[-1]
        src_id = next(n['id'] for n in self.nodes if n['type'] == 'source')
        dst_id = next(n['id'] for n in self.nodes if n['type'] == 'destination')

        if first == src_id and last == dst_id:
            self._trigger_feedback('correct')
        else:
            self.state.errors_this_minigame += 1
            self.state.lives = max(0, self.state.lives - 1)
            self._trigger_feedback('wrong')

    # ── Actualización ──────────────────────────────────────────────

    def update(self, dt: float):
        self.hud.update(dt)
        self._pulse += dt * 3.0

        if self.answered:
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                if self.feedback == 'correct':
                    self.signal = {'action': 'minigame_success',
                                   'errors': self.state.errors_this_minigame}
                elif self.state.lives <= 0:
                    self.signal = {'action': 'minigame_fail'}   # game over
                else:
                    self._retry()   # vidas restantes → reintentar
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
        self._draw_grid()
        self._draw_connections()
        self._draw_path()
        self._draw_nodes()
        self._draw_info_bar()
        self._draw_buttons()

        if self.answered:
            self._draw_feedback_overlay()

        self.hud.draw()

    def _draw_grid(self):
        """Grilla de puntos estilo Matrix."""
        for gx in range(0, WIDTH, 40):
            for gy in range(GAME_TOP, HEIGHT, 40):
                pygame.draw.circle(self.screen, (20, 28, 20), (gx, gy), 1)

    def _draw_connections(self):
        """Dibuja conexiones como líneas delgadas."""
        drawn = set()
        for a, b in self.connections:
            key = (min(a, b), max(a, b))
            if key in drawn:
                continue
            drawn.add(key)
            na = self.nodes[a]
            nb = self.nodes[b]
            pygame.draw.line(self.screen, (40, 60, 40),
                             (na['x'], na['y']), (nb['x'], nb['y']), 2)

    def _draw_path(self):
        """Dibuja la ruta actual del jugador en verde brillante."""
        if len(self.path) < 2:
            return
        for i in range(len(self.path) - 1):
            a = self.nodes[self.path[i]]
            b = self.nodes[self.path[i + 1]]
            pygame.draw.line(self.screen, GREEN,
                             (a['x'], a['y']), (b['x'], b['y']), 4)

    def _draw_nodes(self):
        mx, my = pygame.mouse.get_pos()
        for n in self.nodes:
            nx, ny   = n['x'], n['y']
            ntype    = n['type']
            nid      = n['id']
            in_path  = nid in self.path
            hover    = math.hypot(mx - nx, my - ny) <= NODE_R + 6

            if ntype == 'source':
                fill, bord = (0, 80, 20), GREEN
            elif ntype == 'destination':
                fill, bord = (80, 70, 0), GOLD
            elif ntype == 'infected':
                # Pulso rojo
                pulse_val = abs(math.sin(self._pulse))
                r = int(80 + 100 * pulse_val)
                fill  = (r, 10, 10)
                bord  = (255, int(40 * pulse_val), int(40 * pulse_val))
            else:
                fill = (30, 55, 30) if in_path else (25, 35, 25)
                bord = GREEN if in_path else (60, 100, 60)

            if hover and ntype not in ('infected',) and not self.answered:
                bord = WHITE

            pygame.draw.circle(self.screen, fill,  (nx, ny), NODE_R)
            pygame.draw.circle(self.screen, bord,  (nx, ny), NODE_R, 2)

            # Label
            tc = WHITE if ntype in ('source', 'destination') else (
                RED if ntype == 'infected' else (
                    GREEN if in_path else GRAY_LT))
            font = self.fonts['small']
            s = font.render(n['label'], True, tc)
            self.screen.blit(s, s.get_rect(center=(nx, ny)))

    def _draw_info_bar(self):
        """Barra inferior con la ruta actual."""
        by = HEIGHT - 56
        pygame.draw.rect(self.screen, PANEL, (0, by, WIDTH, 56))
        pygame.draw.line(self.screen, GREEN_DK, (0, by), (WIDTH, by), 1)

        path_str = " → ".join(
            self.nodes[nid]['label'] for nid in self.path
        ) if self.path else "Haz click en SRC para comenzar"
        s = self.fonts['body'].render(f"RUTA:  {path_str}", True, GREEN)
        self.screen.blit(s, (20, by + 16))

    def _draw_buttons(self):
        by = HEIGHT - 56
        bw, bh = 120, 36
        gap = 14

        # RESET
        rx = WIDTH - 2 * (bw + gap)
        self.btn_reset = pygame.Rect(rx, by + 10, bw, bh)
        mx, my = pygame.mouse.get_pos()
        hov_r = self.btn_reset.collidepoint(mx, my)
        pygame.draw.rect(self.screen, (35, 20, 20) if hov_r else (22, 14, 14),
                         self.btn_reset, border_radius=4)
        pygame.draw.rect(self.screen, RED if hov_r else RED_DK,
                         self.btn_reset, 2, border_radius=4)
        s = self.fonts['body'].render("RESET", True, RED if hov_r else RED_DK)
        self.screen.blit(s, s.get_rect(center=self.btn_reset.center))

        # SUBMIT
        sx = WIDTH - bw - gap
        self.btn_submit = pygame.Rect(sx, by + 10, bw, bh)
        hov_s = self.btn_submit.collidepoint(mx, my) and len(self.path) >= 2
        pygame.draw.rect(self.screen, (20, 45, 20) if hov_s else (14, 22, 14),
                         self.btn_submit, border_radius=4)
        pygame.draw.rect(self.screen, GREEN if hov_s else GREEN_DK,
                         self.btn_submit, 2, border_radius=4)
        ts = self.fonts['body'].render("SUBMIT", True, GREEN if hov_s else GREEN_DK)
        self.screen.blit(ts, ts.get_rect(center=self.btn_submit.center))

        # Cafetería wildcard
        cafe_x = 20
        self.btn_cafe = pygame.Rect(cafe_x, by + 10, 160, bh)
        can_cafe = self.state.coins >= COST_CAFE and not self.cafe_used and not self.answered
        hov_c = self.btn_cafe.collidepoint(mx, my) and can_cafe
        bg = (30, 28, 10) if hov_c else (14, 14, 14)
        bc = GOLD if hov_c else ((55, 50, 20) if can_cafe else (35, 35, 35))
        tc = GOLD if hov_c else (GRAY_LT if can_cafe else (50, 50, 50))
        pygame.draw.rect(self.screen, bg, self.btn_cafe, border_radius=4)
        pygame.draw.rect(self.screen, bc, self.btn_cafe, 1, border_radius=4)
        cs = self.fonts['small'].render(
            f"[CF] +10s  -${COST_CAFE}" if not self.cafe_used else "[CF] USADO",
            True, tc)
        self.screen.blit(cs, cs.get_rect(center=self.btn_cafe.center))

    def _draw_feedback_overlay(self):
        if self.feedback == 'correct':
            color = (0, 160, 50)
            msg   = "RUTA SEGURA — PAQUETES RECUPERADOS"
        elif self.feedback == 'wrong':
            color = (180, 30, 30)
            msg   = f"NODO INFECTADO  —  {self.state.lives} advertencia(s) restante(s)"
        else:
            color = (180, 90, 0)
            msg   = f"TIEMPO AGOTADO  —  {self.state.lives} advertencia(s) restante(s)"

        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((*color, 80))
        self.screen.blit(ov, (0, 0))
        s = self.fonts['title'].render(msg, True, WHITE)
        self.screen.blit(s, s.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    # ── Comodines ──────────────────────────────────────────────────

    def _trigger_feedback(self, kind: str):
        self.answered       = True
        self.feedback       = kind
        self.feedback_timer = FEEDBACK_T

    def _retry(self):
        """Borra la ruta. El timer continúa desde donde pausó."""
        self.answered       = False
        self.feedback       = ''
        self.feedback_timer = 0.0
        self.path           = []
        # timer NO se reinicia — sigue desde donde pausó

    def _use_cafe(self):
        if self.cafe_used or self.state.coins < COST_CAFE or self.answered:
            return
        self.state.coins -= COST_CAFE
        self.cafe_used = True
        self.timer += 10
        self.hud.set_timer(self.timer, self.max_timer)
