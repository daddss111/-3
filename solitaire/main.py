import pygame
import sys
import random
import os

pygame.init()

WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Solitaire - Foundation Dragging")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18, bold=True)

GREEN = (20, 120, 60)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
CARD_W, CARD_H = 85, 120

# ---------------- ЗАГРУЗКА КАРТИНОК ----------------
card_images = {}
suits = ["club", "diamond", "heart", "spade"]
suit_symbols = ["♣", "♦", "♥", "♠"]

def get_card_img(rank, suit, face_up):
    if not face_up:
        path = "cards/back.png"
    else:
        name_rank = str(rank)
        if rank == 1: name_rank = "Ace"
        elif rank == 11: name_rank = "Jack"
        elif rank == 12: name_rank = "Queen"
        elif rank == 13: name_rank = "King"
        path = f"cards/{suits[suit]}{name_rank}.png"

    if path in card_images: return card_images[path]

    if os.path.exists(path):
        img = pygame.image.load(path)
        img = pygame.transform.scale(img, (CARD_W, CARD_H))
        card_images[path] = img
        return img
    else:
        surf = pygame.Surface((CARD_W, CARD_H))
        surf.fill(WHITE if face_up else (50, 80, 150))
        pygame.draw.rect(surf, BLACK, (0,0, CARD_W, CARD_H), 2)
        if face_up:
            color = RED if suit in (1, 2) else BLACK
            txt = font.render(f"{rank}{suit_symbols[suit]}", True, color)
            surf.blit(txt, (5, 5))
        card_images[path] = surf
        return surf

# ---------------- КЛАСС КАРТЫ ----------------
class Card:
    def __init__(self, v):
        self.suit = v % 4
        self.rank = (v // 4) + 1
        self.face_up = False
        self.color = RED if self.suit in (1, 2) else BLACK

# ---------------- ИНИЦИАЛИЗАЦИЯ ----------------
deck = [Card(i) for i in range(52)]
random.shuffle(deck)

tableau = [[] for _ in range(7)]
foundation = [[] for _ in range(4)]
stock = deck[:]
waste = []

for i in range(7):
    for j in range(i + 1):
        c = stock.pop()
        if j == i: c.face_up = True
        tableau[i].append(c)

drag = []
drag_source = None 

def tx(i): return 60 + i * 140
def ty(j): return 160 + j * 30
def fx(i): return 600 + i * 100
fy = 40

stock_rect = pygame.Rect(60, 40, CARD_W, CARD_H)
waste_rect = pygame.Rect(180, 40, CARD_W, CARD_H)

# ---------------- ЛОГИКА ----------------
def can_place_tableau(card, col):
    if not col: return card.rank == 13
    top = col[-1]
    return card.rank == top.rank - 1 and card.color != top.color

def can_place_foundation(card, f_idx):
    target = foundation[f_idx]
    if not target: return card.rank == 1
    top = target[-1]
    return card.rank == top.rank + 1 and card.suit == top.suit

# ---------------- ЦИКЛ ----------------
while True:
    mx, my = pygame.mouse.get_pos()
    
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()

        if e.type == pygame.MOUSEBUTTONDOWN:
            # 1. Колода
            if stock_rect.collidepoint(e.pos):
                if stock:
                    c = stock.pop(); c.face_up = True
                    waste.append(c)
                else:
                    stock = waste[::-1]
                    for c in stock: c.face_up = False
                    waste = []
            
            # 2. Сброс
            elif waste_rect.collidepoint(e.pos) and waste:
                drag = [waste.pop()]
                drag_source = "waste"

            # 3. Foundation (Верхние стопки) - ТЕПЕРЬ МОЖНО ЗАБИРАТЬ
            else:
                found_click = False
                for i in range(4):
                    if pygame.Rect(fx(i), fy, CARD_W, CARD_H).collidepoint(e.pos):
                        if foundation[i]:
                            drag = [foundation[i].pop()]
                            drag_source = ("foundation", i)
                            found_click = True
                        break
                
                # 4. Игровое поле
                if not found_click:
                    for i in range(7):
                        for j in range(len(tableau[i])-1, -1, -1):
                            c = tableau[i][j]
                            if c.face_up and pygame.Rect(tx(i), ty(j), CARD_W, CARD_H).collidepoint(e.pos):
                                drag = tableau[i][j:]
                                tableau[i] = tableau[i][:j]
                                drag_source = i
                                break
                        if drag: break

        if e.type == pygame.MOUSEBUTTONUP:
            if drag:
                placed = False
                # Пытаемся положить в Foundation
                for i in range(4):
                    if pygame.Rect(fx(i), fy, CARD_W, CARD_H).collidepoint(e.pos):
                        if len(drag) == 1 and can_place_foundation(drag[0], i):
                            foundation[i].append(drag[0])
                            placed = True
                        break
                
                # Пытаемся положить в Tableau
                if not placed:
                    for i in range(7):
                        if pygame.Rect(tx(i), 160, CARD_W, 600).collidepoint(e.pos):
                            if can_place_tableau(drag[0], tableau[i]):
                                tableau[i].extend(drag)
                                placed = True
                            break
                
                # Возврат, если не подошло
                if not placed:
                    if drag_source == "waste":
                        waste.append(drag[0])
                    elif isinstance(drag_source, tuple) and drag_source[0] == "foundation":
                        foundation[drag_source[1]].append(drag[0])
                    else:
                        tableau[drag_source].extend(drag)
                else:
                    # Открываем карту, если забрали из стопки поля
                    if isinstance(drag_source, int) and tableau[drag_source]:
                        tableau[drag_source][-1].face_up = True
                
                drag, drag_source = [], None

    # ---------------- ОТРИСОВКА ----------------
    screen.fill(GREEN)
    
    pygame.draw.rect(screen, BLACK, stock_rect, 2)
    pygame.draw.rect(screen, BLACK, waste_rect, 2)
    for i in range(4): pygame.draw.rect(screen, BLACK, (fx(i), fy, CARD_W, CARD_H), 2)

    if stock: screen.blit(get_card_img(0, 0, False), stock_rect.topleft)
    if waste: screen.blit(get_card_img(waste[-1].rank, waste[-1].suit, True), waste_rect.topleft)

    for i, f_col in enumerate(foundation):
        if f_col: screen.blit(get_card_img(f_col[-1].rank, f_col[-1].suit, True), (fx(i), fy))

    for i, col in enumerate(tableau):
        for j, c in enumerate(col):
            if c not in drag:
                img = get_card_img(c.rank, c.suit, c.face_up)
                screen.blit(img, (tx(i), ty(j)))

    for i, c in enumerate(drag):
        img = get_card_img(c.rank, c.suit, True)
        screen.blit(img, (mx - 40, my - 20 + i * 30))

    pygame.display.flip()
    clock.tick(60)