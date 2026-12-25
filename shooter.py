import random

import pygame

pygame.init()
WIDTH, HEIGHT = 480, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)


def new_game():
    player = pygame.Rect(WIDTH // 2 - 25, HEIGHT - 60, 50, 30)
    return player, [], [], 0, False  # player, bullets, enemies, score, over


player, bullets, enemies, score, over = new_game()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not over:
                bullets.append(pygame.Rect(player.centerx - 3, player.top, 6, 14))
            if event.key == pygame.K_r and over:
                player, bullets, enemies, score, over = new_game()

    if not over:
        keys = pygame.key.get_pressed()
        player.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 7
        player.clamp_ip(screen.get_rect())

        if random.random() < 0.025:
            enemies.append(pygame.Rect(random.randint(0, WIDTH - 36), -36, 36, 36))

        for bullet in bullets[:]:
            bullet.y -= 10
            if bullet.bottom < 0:
                bullets.remove(bullet)

        for enemy in enemies[:]:
            enemy.y += 3 + score // 10
            hit = enemy.collidelist(bullets)
            if hit != -1:
                bullets.pop(hit)
                enemies.remove(enemy)
                score += 1
            elif enemy.colliderect(player) or enemy.top > HEIGHT:
                over = True

    screen.fill((10, 10, 30))
    pygame.draw.rect(screen, (60, 200, 255), player)
    for bullet in bullets:
        pygame.draw.rect(screen, (255, 230, 80), bullet)
    for enemy in enemies:
        pygame.draw.ellipse(screen, (255, 80, 80), enemy)
    screen.blit(font.render(f"Score: {score}", True, "white"), (10, 10))
    if over:
        text = font.render("Game over! Press R to restart", True, "white")
        screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()