import pygame
from pygame.locals import *
from sys import exit
import os
import random
import tensorflow as tf
import numpy as np

pygame.init()

main_directory = os.path.dirname(__file__)
images_directory = os.path.join(main_directory, 'images')
sounds_directory = os.path.join(main_directory, 'sounds')

screen_width = 640
screen_height = 480

white = (255, 255, 255)

clock = pygame.time.Clock()
gameSpeed = 10
paused = False
score = 0
font = pygame.font.Font(None, 36)

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Dinossauro Neat')

sprite_sheet = pygame.image.load(os.path.join(images_directory, 'dinoSpritesheet.png')).convert_alpha()

class Dino(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.dino_images = []
        for i in range(3):
            img = sprite_sheet.subsurface((i * 32, 0), (32, 32))
            img = pygame.transform.scale(img, (32*3, 32*3))
            self.dino_images.append(img)

        self.index = 0
        self.image = self.dino_images[self.index]
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.initialPositionY = screen_height - 64 - 96//2
        self.rect.center = [100, screen_height - 64]
        self.jump = False

    def leap(self):
        self.jump = True
    
    def update(self):
        if self.jump == True:
            if self.rect.y <= 200:
                self.jump = False
            self.rect.y -= 20
        else:
            if self.rect.y < self.initialPositionY:
                self.rect.y += 20
            else:
                self.rect.y = self.initialPositionY

        if self.index > 2:
            self.index = 0
        self.index += 0.25
        self.image = self.dino_images[int(self.index)]

class Floor(pygame.sprite.Sprite):
    def __init__(self, positionX):
        pygame.sprite.Sprite.__init__(self)
        self.image = sprite_sheet.subsurface((6 * 32, 0), (32,32))
        self.image = pygame.transform.scale(self.image, (32*2, 32*2))
        self.rect = self.image.get_rect()
        self.rect.y = screen_height - 64
        self.rect.x = positionX * 64


    def update(self):
        if paused: 
            pass
        else:
            if self.rect.topright[0] < 0:
                self.rect.x = screen_width
            self.rect.x -= 10

class Cactus(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = sprite_sheet.subsurface((5*32, 0), (32,32))
        self.image = pygame.transform.scale(self.image, (32*3, 32*3))
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.y = screen_height - 77 - 96//2
        self.initialPositionX = screen_width
        self.rect.x = self.initialPositionX

    def update(self):
        if paused:
           pass
        else:
            if self.rect.topright[0] < 0:
                self.rect.x = screen_width
            self.rect.x -= gameSpeed

class Clouds(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)

        self.image = sprite_sheet.subsurface((7*32, 0), (32, 32))
        self.image = pygame.transform.scale(self.image, (32*3, 32*3))
        self.rect = self.image.get_rect()
        self.rect.x = screen_width - random.randrange(30, 300, 90)
    
    def update(self):
        if paused:
           pass
        else:
            if self.rect.topright[0] < 0:
             self.rect.x = screen_width
             self.rect.y = random.randrange(50, 200, 50)
            self.rect.x -= gameSpeed

class FlyingDino(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.dino_images = []
        for i in range (3, 5):
            img = sprite_sheet.subsurface((i*32, 0), (32, 32))
            img = pygame.transform.scale(img, (32*3, 32*3))
            self.dino_images.append(img)
        self.index = 0
        self.image = self.dino_images[self.index]
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect.center = (screen_width, 300)
        self.rect.x = screen_width

    def update(self):

            if self.rect.topright[0] < 0:
                self.rect.x = screen_width
            self.rect.x -= gameSpeed

            if self.index > 1:
                self.index = 0
            self.index += 0.25
            self.image = self.dino_images[int(self.index)] 

model = tf.keras.Sequential([
    tf.keras.layers.Dense(16, activation='relu', input_shape=(5,)),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(2, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy')

X_train = []
y_train = []

    
def chooseObstacle():
    enemy = random.choice([0,1])
    return Cactus() if enemy == 0 else FlyingDino()

def get_state(dino, obstacle):

    distance = obstacle.rect.x - dino.rect.x

    height = obstacle.rect.y

    y = dino.rect.y

    speed = gameSpeed

    obstacle_type = 0 if isinstance(obstacle, Cactus) else 1

    return np.array([distance, height, y, speed, obstacle_type], dtype=float)

obstacle = chooseObstacle()
allObstacles = pygame.sprite.Group(obstacle)

allSprites = pygame.sprite.Group()
dino = Dino()
allSprites.add(dino)

for i in range(screen_width*2//64):
    floor = Floor(i)
    allSprites.add(floor)

for i in range(4):
    clouds = Clouds()
    allSprites.add(clouds)


def restart_game():
    global score, paused, obstacle, allObstacles, dino, allSprites
    score = 0
    paused = False

    dino.rect.center = [100, screen_height - 64]
    dino.jump = False

    obstacle = chooseObstacle()
    allObstacles.empty()
    allObstacles.add(obstacle)

    for sprite in allSprites:
        if isinstance(sprite, Clouds):
            sprite.rect.x = screen_width - random.randrange(30, 300, 90)

while True:
    clock.tick(60)
    screen.fill(white)

    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()
        if event.type == KEYDOWN:
            if event.key == K_SPACE and dino.rect.y == dino.initialPositionY:
                dino.leap()
            elif event.key == K_RETURN and paused:
                pass

    state = get_state(dino, obstacle)
    state_tensor = tf.convert_to_tensor([state], dtype=tf.float32)
    if os.path.exists('./dino_model'):
        prediction = loaded_model.predict(state_tensor)
    else:
        prediction = model.predict(state_tensor)
    action = tf.argmax(prediction[0]).numpy()

    if action == 1 and dino.rect.y == dino.initialPositionY and isinstance(obstacle, Cactus):
        dino.leap()

    if obstacle.rect.x - dino.rect.x < 150 and dino.rect.y == dino.initialPositionY:
        action_onehot = [0, 1] 
    else:
        action_onehot = [1, 0]

    X_train.append(state)
    y_train.append(action_onehot)

    if not paused:
        score += 1
        allObstacles.update()
        allSprites.update()

        if obstacle.rect.right < 0:
            allObstacles.empty()
            obstacle = chooseObstacle()
            allObstacles.add(obstacle)
       
        if pygame.sprite.collide_mask(dino, obstacle):
            paused = True
            restart_game()

        if score % 100 == 0 and gameSpeed <= 10:
            gameSpeed += 1

        if len(X_train) > 0 and score % 100 == 0:
            model.fit(np.array(X_train), np.array(y_train), epochs=3, verbose=0)
            X_train.clear()
            y_train.clear()
            model.save('./dino_model.h5')

    allSprites.draw(screen)
    allObstacles.draw(screen)
    score_text = font.render(f'Score: {score}', True, (0, 0, 0))
    screen.blit(score_text, (10, 10))
    pygame.display.flip()
