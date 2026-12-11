from pygame import *
from settings import * 
from random import randint

import sounddevice as sd
import numpy as np

sr = 16000
block = 256
mic_level = 0.0

def audio_cb(indata,frames,time,status):
    global mic_level
    if status:
        return
    rms = float(np.sqrt(np.mean(indata ** 2)))
    mic_level = 0.85 * mic_level + 0.15 * rms

THRESH = 0.001
voice_cooldown = 0

init()

screen = display.set_mode((WINDOW_WIDTH, 
                           WINDOW_HEIGHT))
clock = time.Clock()
# !100
player_rect = Rect(150, 
                   WINDOW_HEIGHT / 2 - PLAYER_SIZE,
                   PLAYER_SIZE,
                   PLAYER_SIZE)

def generate_pipes(count):
    pipes = []
    start_x = WINDOW_WIDTH
    for _ in range(count):
        height = randint(MIN_HEIGHT, MAX_HEIGHT) # !!! 200
        top_pipe = Rect(start_x, 0, PIPE_WIDTH, height)
        bottom_pipe = Rect(
            start_x,
            height + GAP,
            PIPE_WIDTH,
            WINDOW_HEIGHT - height - GAP
        )
        pipes.extend([top_pipe, bottom_pipe])
        start_x += DISTANCE
    return pipes

velocity_y = 0
pipes = generate_pipes(150)  #!!!!!!!
lose = False
 
with sd.InputStream(samplerate=sr,channels=1,blocksize= block, callback=audio_cb):
    while True:
        for e in event.get(): 
            if e.type == QUIT: 
                quit()

        if not lose:
            if voice_cooldown > 0:
                voice_cooldown -= 1

            if mic_level > THRESH and voice_cooldown == 0:
                velocity_y =-JUMP_SPEED
                voice_cooldown = 12
                
            keys = key.get_pressed()
            if keys[K_SPACE]:
                velocity_y = -JUMP_SPEED

            velocity_y += GRAVITY
            player_rect.y += velocity_y
        else:
            player_rect.y += velocity_y
            velocity_y += GRAVITY
            
        screen.fill(BACKGROUND_COLOR)
        draw.rect(screen, PLAYER_COLOR, player_rect)
        for pipe in pipes[:]: #!!!!!!!!!!!!
            if not lose: #!!!!!!!
                pipe.x -= PIPE_SPEED
                if player_rect.colliderect(pipe):#!!!!!!!!!!!!
                    lose = True#!!!!!!!!!!!!
                if pipe.right < 0:
                    pipes.remove(pipe)
                    continue
            draw.rect(screen, PIPE_COLOR, pipe)

        if len(pipes) < 8: #!!!!!!!!!!!!
            pipes.extend(generate_pipes(150)) #!!!!!!!!!!!!

        if lose:
            player_rect.y += velocity_y
            velocity_y *= 1.1
            if player_rect.bottom >= WINDOW_HEIGHT:
                player_rect.bottom = WINDOW_HEIGHT
                velocity_y = 0
        if not lose:
            if player_rect.y >= WINDOW_HEIGHT - player_rect.y:
                lose = True
            if player_rect.y < 0:
                lose = True
                velocity_y = 0

        display.update()
        clock.tick(FPS)