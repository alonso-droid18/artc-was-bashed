"""Entry point — ARTC WAS BASHED."""
import os
import sys

# Asegurar directorio correcto
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pygame
from settings import WIDTH, HEIGHT, FPS, TITLE, BG


def main():
    pygame.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.display.set_caption(TITLE)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    # Icono generado programáticamente
    icon = pygame.Surface((32, 32))
    icon.fill((13, 13, 13))
    pygame.draw.rect(icon, (0, 255, 65), (2, 2, 28, 28), 2)
    f = pygame.font.Font(None, 20)
    t = f.render(">_", True, (0, 255, 65))
    icon.blit(t, (6, 10))
    pygame.display.set_icon(icon)

    clock = pygame.time.Clock()

    from game import GameManager
    game = GameManager(screen)

    while True:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            game.handle_event(event)

        game.update(dt)
        screen.fill(BG)   # limpiar antes de que game.draw() pinte todo
        game.draw()
        pygame.display.flip()


if __name__ == '__main__':
    main()
