import pygame

class Button:
    def __init__(self, rect, text, color=(90, 90, 120), font_size=26):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover = False
        self.font = pygame.font.SysFont(None, font_size)

    def draw(self, surface):
        col = self.color
        if self.hover:
            col = tuple(min(c + 50, 255) for c in col)
        pygame.draw.rect(surface, col, self.rect)
        border = (255, 255, 255) if self.hover else (30, 30, 40)
        pygame.draw.rect(surface, border, self.rect, 2)
        t = self.font.render(self.text, True, (255, 255, 255))
        surface.blit(t, (self.rect.centerx - t.get_width() // 2,
                         self.rect.centery - t.get_height() // 2))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONUP and event.button == 1 \
            and self.rect.collidepoint(event.pos)

    def check_hover(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)