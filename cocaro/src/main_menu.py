import pygame
from menu_screen import MenuScreen # <<< SỬA LỖI Ở ĐÂY
from config import WIDTH_WINDOW, HEIGHT_WINDOW

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH_WINDOW, HEIGHT_WINDOW))
    pygame.display.set_caption("Caro Game Menu")

    menu = MenuScreen(screen)

    while True:
        menu.draw()

if __name__ == '__main__':
    main()