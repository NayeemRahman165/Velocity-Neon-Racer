from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import pygame
import os
import sys
from math import sin, cos

# ================= SAFE SOUND =================
sound_enabled = True
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
except:
    print("Audio device not found")
    sound_enabled = False

if sound_enabled:
    try:
        jump_sound = pygame.mixer.Sound("jump.wav")
        crash_sound = pygame.mixer.Sound("crash.wav")
        pygame.mixer.music.load("bg.wav")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
    except:
        print("Sound Error")
        sound_enabled = False

# ================= HIGH SCORE =================
HIGH_SCORE_FILE = "highscore.txt"

def load_high_score():
    try:
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, "r") as f:
                return int(f.read())
    except:
        return 0
    return 0

def save_high_score(score):
    try:
        hs = load_high_score()
        if score > hs:
            with open(HIGH_SCORE_FILE, "w") as f:
                f.write(str(score))
    except:
        pass

high_score = load_high_score()

# ================= GAME =================
WIDTH, HEIGHT = 500, 700

MENU, PLAYING, GAME_OVER = 0, 1, 2
state = MENU

lanes = [-0.5, 0.0, 0.5]
lane_index = 1

player_x = lanes[lane_index]
player_y = -0.8

jumping = False
jump_velocity = 0
gravity = -0.0025

enemies = []
score = 0
speed = 0.008
road_offset = 0

explosion_active = False
explosion_size = 0

level = 1

# ================= RESET =================
def reset_game():
    global player_x, player_y, enemies, score
    global jumping, jump_velocity, lane_index, speed, explosion_active, level

    lane_index = 1
    player_x = lanes[lane_index]
    player_y = -0.8

    enemies = []
    score = 0
    jumping = False
    jump_velocity = 0
    speed = 0.008
    explosion_active = False
    level = 1

# ================= TEXT =================
def draw_text(x, y, text):
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

# ================= CIRCLE =================
def draw_circle(cx, cy, r):
    glBegin(GL_TRIANGLE_FAN)
    for i in range(30):
        angle = 2 * 3.1416 * i / 30
        glVertex2f(cx + r * cos(angle), cy + r * sin(angle))
    glEnd()

# ================= ROAD =================
def draw_road():
    global road_offset

    glColor3f(0.08, 0.08, 0.08)
    glBegin(GL_QUADS)
    glVertex2f(-0.8, -1)
    glVertex2f(0.8, -1)
    glVertex2f(0.8, 1)
    glVertex2f(-0.8, 1)
    glEnd()

    glColor3f(1, 1, 1)
    glBegin(GL_LINES)
    for i in range(-20, 20):
        y = i * 0.2 + road_offset
        glVertex2f(-0.25, y)
        glVertex2f(-0.25, y + 0.1)
        glVertex2f(0.25, y)
        glVertex2f(0.25, y + 0.1)
    glEnd()

# ================= CAR =================
def draw_car(x, y, color, is_player=True):
    if is_player:
        w, h = 0.06, 0.09
    else:
        w, h = 0.045, 0.07

    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x - w, y - h/2)
    glVertex2f(x + w, y - h/2)
    glVertex2f(x + w, y + h/2)
    glVertex2f(x - w, y + h/2)
    glEnd()

    glColor3f(0.2, 0.6, 0.8)
    glBegin(GL_TRIANGLES)
    glVertex2f(x - w*0.6, y + h/2)
    glVertex2f(x + w*0.6, y + h/2)
    glVertex2f(x, y + h*0.9)
    glEnd()

    glColor3f(0.1, 0.1, 0.1)
    draw_circle(x - w*0.6, y - h/2, 0.015)
    draw_circle(x + w*0.6, y - h/2, 0.015)
    draw_circle(x - w*0.6, y + h*0.1, 0.015)
    draw_circle(x + w*0.6, y + h*0.1, 0.015)

# ================= EXPLOSION =================
def draw_explosion(x, y, size):
    glColor3f(1, 0.5, 0)
    draw_circle(x, y, size)
    glColor3f(1, 1, 0)
    draw_circle(x, y, size * 0.6)

# ================= ENEMY =================
def spawn_enemy():
    enemies.append([random.choice(lanes), 1.0])

# ================= UPDATE =================
def update(value):
    global road_offset, score, state, speed
    global player_y, jumping, jump_velocity
    global explosion_active, explosion_size, high_score, level

    if state == PLAYING:

        # ===== LEVEL SYSTEM (UPDATED) =====
        if score <= 300:
            level = 1
        elif score <= 700:
            level = 2
        elif score <= 1300:
            level = 3
        else:
            level = 4   # NEW

        road_offset -= speed
        if road_offset < -0.2:
            road_offset = 0

        # SPEED unchanged
        if score < 300:
            speed = 0.027
        elif score < 700:
            speed = 0.036
        elif score < 1000:
            speed = 0.045
        elif score < 1300:
            speed = 0.050    
        else:
            speed = 0.054

        if jumping:
            player_y += jump_velocity
            jump_velocity += gravity
            if player_y <= -0.8:
                player_y = -0.8
                jumping = False

        for e in enemies:
            e[1] -= speed

        enemies[:] = [e for e in enemies if e[1] > -1]

        # ===== ENEMY CONTROL (UPDATED) =====
        if level == 1:
            spawn_rate = 0.02
            max_enemies = 2
        elif level == 2:
            spawn_rate = 0.035
            max_enemies = 4
        elif level == 3:
            spawn_rate = 0.05
            max_enemies = 6
        else:
            spawn_rate = 0.065
            max_enemies = 8   # LEVEL 4

        if random.random() < spawn_rate and len(enemies) < max_enemies:
            spawn_enemy()

        player_safe = jumping and player_y > -0.75

        for e in enemies:
            if abs(e[0] - player_x) < 0.08 and abs(e[1] - player_y) < 0.12:
                if player_safe:
                    continue
                if sound_enabled:
                    try:
                        crash_sound.play()
                    except:
                        pass
                explosion_active = True
                explosion_size = 0.05
                state = GAME_OVER
                save_high_score(score)
                high_score = load_high_score()

        score += 1

    if explosion_active:
        explosion_size += 0.02
        if explosion_size > 0.3:
            explosion_active = False

    glutPostRedisplay()
    glutTimerFunc(16, update, 0)

# ================= DISPLAY =================
def display():
    glClear(GL_COLOR_BUFFER_BIT)

    if state == MENU:
        glColor3f(0, 1, 1)
        draw_text(-0.4, 0.2, "Velocity Neon Racer")
        draw_text(-0.3, 0.0, "Press ENTER")

    elif state == PLAYING:
        draw_road()
        draw_car(player_x, player_y, (0.7, 0, 1), True)
        for e in enemies:
            draw_car(e[0], e[1], (1, 0, 0), False)
        glColor3f(1, 1, 0)
        draw_text(-0.95, 0.9, f"Score: {score}")
        draw_text(-0.95, 0.85, f"High Score: {high_score}")
        draw_text(0.6, 0.9, f"Level: {level}")

    elif state == GAME_OVER:
        draw_road()
        if explosion_active:
            draw_explosion(player_x, player_y, explosion_size)
        glColor3f(1, 0, 0)
        draw_text(-0.25, 0.2, "GAME OVER")
        glColor3f(1, 1, 0)
        draw_text(-0.35, 0.05, f"Score: {score}")
        draw_text(-0.4, -0.05, f"High Score: {high_score}")
        glColor3f(0, 1, 0)
        draw_text(-0.45, -0.3, "PLAY AGAIN (Press R)")

    glutSwapBuffers()

# ================= INPUT =================
def special_keys(key, x, y):
    global lane_index, player_x
    if state == PLAYING:
        if key == GLUT_KEY_LEFT and lane_index > 0:
            lane_index -= 1
        elif key == GLUT_KEY_RIGHT and lane_index < 2:
            lane_index += 1
        player_x = lanes[lane_index]

def keyboard(key, x, y):
    global jumping, jump_velocity, state
    if key == b'\r' and state == MENU:
        reset_game()
        state = PLAYING
    if key == b'v' and state == PLAYING:
        if not jumping:
            jumping = True
            jump_velocity = 0.064
            if sound_enabled:
                try:
                    jump_sound.play()
                except:
                    pass
    if key == b'r' and state == GAME_OVER:
        reset_game()
        state = PLAYING

# ================= INIT =================
def init():
    glClearColor(0, 0, 0, 1)
    gluOrtho2D(-1, 1, -1, 1)

glutInit(sys.argv)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(WIDTH, HEIGHT)
glutCreateWindow(b"Velocity Neon Racer - 1.5x Speed")

init()
glutDisplayFunc(display)
glutSpecialFunc(special_keys)
glutKeyboardFunc(keyboard)
glutTimerFunc(0, update, 0)

glutMainLoop()