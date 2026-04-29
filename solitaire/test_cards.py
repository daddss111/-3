import pygame

pygame.init()

screen = pygame.display.set_mode((800, 600))

img = pygame.image.load("cards/club2.png")
img = pygame.transform.scale(img, (80, 120))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    screen.fill((0, 120, 0))
    screen.blit(img, (100, 100))
    pygame.display.flip()