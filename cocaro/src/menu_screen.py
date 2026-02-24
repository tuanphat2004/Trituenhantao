import sys
import os
import subprocess
import pygame
import pygame_menu
from config import WIDTH_WINDOW, HEIGHT_WINDOW  # <<< ĐÃ SỬA LỖI Ở ĐÂY

class MenuScreen:
    def __init__(self, screen):
        self.screen = screen

        # Load ảnh nền
        try:
            # Sửa đường dẫn ảnh để linh hoạt hơn
            current_dir = os.path.dirname(__file__) # Thư mục 'src'
            project_dir = os.path.dirname(current_dir) # Thư mục 'COCARO'
            image_path = os.path.join(project_dir, "anh", "caro.jpg")
            
            print("Đường dẫn ảnh:", image_path)
            self.bg = pygame.transform.scale(
                pygame.image.load(image_path),
                (WIDTH_WINDOW, HEIGHT_WINDOW)
            )
        except Exception as e:
            print("Không thể load ảnh nền:", e)
            self.bg = pygame.Surface((WIDTH_WINDOW, HEIGHT_WINDOW))
            self.bg.fill((30, 30, 30))

        # Theme menu (giữ nguyên)
        theme = pygame_menu.Theme(
            background_color=(0, 0, 0, 0),
            widget_background_color=(0, 0, 0, 0),
            title_background_color=(0, 0, 128),
            title_font_shadow=True,
            widget_font=pygame_menu.font.FONT_FRANCHISE,
            widget_font_color=(0, 0, 0),
            widget_margin=(0, 10),
            widget_padding=10,
            widget_font_size=60,
            title_font_size=40,
            selection_color=(255, 0, 0),
        )

        self.menu = pygame_menu.Menu('Caro Game', WIDTH_WINDOW, HEIGHT_WINDOW, theme=theme)
        self.menu.add.button("Play PvP", self.start_pvp_game)
        self.menu.add.button("Play vs AI", self.start_pvc)
        self.menu.add.button("Quit", self.exit_game)

    def start_pvc(self):
        pygame.quit()
        script_path = os.path.join(os.path.dirname(__file__), "gui.py")
        subprocess.Popen([sys.executable, script_path], 
                         creationflags=subprocess.DETACHED_PROCESS)
        sys.exit()

    def start_pvp_game(self):
        pygame.quit()
        script_path = os.path.join(os.path.dirname(__file__), "gui_pvp.py")
        subprocess.Popen([sys.executable, script_path], 
                         creationflags=subprocess.DETACHED_PROCESS)
        sys.exit()

    def exit_game(self):
        pygame.quit()
        sys.exit()

    def draw(self):
        self.screen.blit(self.bg, (0, 0))
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.exit_game()
        self.menu.update(events)
        self.menu.draw(self.screen)
        pygame.display.flip()

    def mainLoop(self):
        while True:
            self.draw()

# Cho phép chạy độc lập nếu cần (test riêng file menu)
if __name__ == '__main__':
    pygame.init()
    screen = pygame.display.set_mode((WIDTH_WINDOW, HEIGHT_WINDOW))
    pygame.display.set_caption("Caro Game Menu")
    menu = MenuScreen(screen)
    menu.mainLoop()