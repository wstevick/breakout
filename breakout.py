#!/usr/bin/env python3
import random

import pygame

block_size = 20
dims = pygame.Vector2(30.0, 50.0)
paddle_start = pygame.Vector2(dims[0] / 2, dims[1] - 2)
paddle_radius = 2
ball_radius = 1
ball_start = paddle_start.copy()
ball_start.y -= ball_radius + paddle_radius
paddle_speed = 40
paddle_kick = 35
gravity = 20
bounciness = 0.95
min_block_speed = 1
block_speed_per_score = 0.01
vertical_density = 1.5
regularity = .9
# equals 1/2 * air density * actual drag coefficient * ball area / ball mass
drag_coeff = 0.005


def main():
    pygame.init()
    screen = pygame.display.set_mode(dims * block_size)

    clock = pygame.time.Clock()
    unrendered = 0
    fps = 60
    dt = 1 / fps
    paddle_pos = paddle_start.copy()
    ball_pos = ball_start.copy()
    ball_vel = pygame.Vector2(20, 50)
    total_density = vertical_density / dims.x
    min_sep = regularity / total_density**0.5
    blocks = {}
    blocks_made = 0
    to_next_block = 0
    score = 0
    font = pygame.font.Font(size=60)
    block_speed = min_block_speed
    while True:
        unrendered += clock.tick(fps) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                pygame.quit()
                return
        pressed = pygame.key.get_pressed()
        paddle_vel = (
            pygame.Vector2(pressed[pygame.K_RIGHT] - pressed[pygame.K_LEFT], 0)
            * paddle_speed
        )

        while unrendered >= dt:
            unrendered -= dt
            to_next_block -= dt

            ball_vel += pygame.Vector2(0, gravity) * dt
            ball_vel -= ball_vel * ball_vel.length() * drag_coeff * dt
            ball_pos += ball_vel * dt
            paddle_pos += paddle_vel * dt

            if paddle_pos.distance_to(ball_pos) < paddle_radius + ball_radius:
                n = (ball_pos - paddle_pos).normalize()
                rvel = ball_vel - paddle_vel
                perp_mag = rvel.dot(n)
                if perp_mag < 0:
                    vperp = perp_mag * n
                    vpar = rvel - vperp
                    rvel = vpar - bounciness * vperp + paddle_kick * n
                    ball_vel = rvel + paddle_vel

            delete_ids = []
            for id_, block in blocks.items():
                if block.y - 0.5 > dims.y:
                    delete_ids.append(id_)
                    score -= 5
                if ball_pos.distance_to(block) < ball_radius + 0.5:
                    rvel = ball_vel - pygame.Vector2(0, block_speed)
                    n = (ball_pos - block).normalize()
                    perp_mag = rvel.dot(n)
                    if perp_mag < 0:
                        vperp = perp_mag * n
                        vpar = rvel - vperp
                        rvel = vpar - bounciness * vperp
                        ball_vel = rvel + paddle_vel
                    delete_ids.append(id_)
                    score += 1
            for removed in delete_ids:
                del blocks[removed]

            block_speed = max(min_block_speed, block_speed_per_score * score)

            if ball_pos.x < ball_radius and ball_vel.x < 0:
                ball_vel.x *= -bounciness
                ball_pos.x = ball_radius
            if ball_pos.x > dims.x - ball_radius and ball_vel.x > 0:
                ball_vel.x *= -bounciness
                ball_pos.x = dims.x - ball_radius
            if ball_pos.y < ball_radius and ball_vel.y < 0:
                ball_vel.y *= -bounciness
                ball_pos.y = ball_radius
            if ball_pos.y > dims.y - ball_radius and ball_vel.y > 0:
                ball_vel.y *= -bounciness
                ball_pos.y = dims.y - ball_radius
            paddle_pos.x = max(min(paddle_pos.x, dims.x - paddle_radius), paddle_radius)

            block_delay = 1 / vertical_density / block_speed
            for _ in range(400):
                if to_next_block > 0:
                    break
                new_pos = pygame.Vector2(random.random() * (dims.x - 1) + 0.5, 0.5)
                if any(
                    new_pos.distance_to(other) < min_sep
                    for other in blocks.values()
                ):
                    continue
                blocks[blocks_made] = new_pos
                blocks_made += 1
                to_next_block += block_delay
            for block in blocks.values():
                block.y += block_speed * dt

        screen.fill("black")
        pygame.draw.circle(
            screen, "purple", paddle_pos * block_size, paddle_radius * block_size
        )
        pygame.draw.circle(
            screen, "blue", ball_pos * block_size, ball_radius * block_size
        )
        for block in blocks.values():
            pygame.draw.circle(
                screen,
                "white" if block.y < dims.y - (dims.y - paddle_pos.y) * 2 else "red",
                block * block_size,
                block_size / 2,
            )
        score_line = font.render(f"Score: {score}", True, "white")
        screen.blit(score_line, (0, screen.get_height() - score_line.get_height()))
        pygame.display.flip()


if __name__ == "__main__":
    main()
