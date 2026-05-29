import os
import pygame
from pygame.locals import *
import random
import time
import argparse

# Constants
SIZE = 40
BACKGROUND_COLOR = (100, 255, 190)
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 500
# Level configuration
MAX_LEVEL = 10
LEVELS = {
    1: {"speed": 0.30, "title": "Beginner"},
    2: {"speed": 0.26, "title": "Easy"},
    3: {"speed": 0.22, "title": "Normal"},
    4: {"speed": 0.18, "title": "Hard"},
    5: {"speed": 0.15, "title": "Expert"},
    6: {"speed": 0.12, "title": "Master"},
    7: {"speed": 0.10, "title": "Legend"},
    8: {"speed": 0.09, "title": "Champion"},
    9: {"speed": 0.085, "title": "Ultimate"},
    10: {"speed": 0.08, "title": "Insane"},
}

# Unlock scores: number of apples eaten required to unlock each level.
# Interpretation: to complete Level 1 you need 10 apples (unlock Level 2),
# to complete Level 2 you need 20 apples (unlock Level 3), to complete Level 3
# you need 30 apples (unlock Level 4), then each subsequent level requires +5 apples.
LEVEL_UNLOCK_SCORES = {1: 0, 2: 10, 3: 20, 4: 30}
for lvl in range(5, MAX_LEVEL + 1):
    LEVEL_UNLOCK_SCORES[lvl] = LEVEL_UNLOCK_SCORES[lvl - 1] + 5

class Apple:
    def __init__(self, parent_screen):
        self.parent_screen = parent_screen
        apple_img_path = os.path.join(os.path.dirname(__file__), "resources", "apple.jpg")
        self.apple = pygame.image.load(apple_img_path).convert()
        self.x = 120 
        self.y = 120 



    def draw(self):
        self.parent_screen.blit(self.apple, (self.x, self.y))
        pygame.display.flip()

    def move(self):
        
        self.x =random.randint(0, 10 ) * SIZE
        self.y =random.randint(0, 8) * SIZE
        
            
class snake:
    def __init__(self, parent_screen, length):
        self.length = length
        self.parent_screen= parent_screen
        block_img_path = os.path.join(os.path.dirname(__file__), "resources", "block.jpg")
        self.block = pygame.image.load(block_img_path).convert()
        snakeface_img_path = os.path.join(os.path.dirname(__file__), "resources", "snakeface.png")
        self.snakeface = pygame.image.load(snakeface_img_path).convert()
        self.x = [40]*length
        self.y = [40]*length
        self.direction = 'down'

    def increase_length(self):
        self.length += 1
        self.x.append(-1)
        self.y.append(-1)

    def move_left(self):
        self.direction = 'left'

    def move_right(self):
         self.direction = 'right'


    def move_up(self):
         self.direction = 'up'


    def move_down(self):
         self.direction = 'down'


    def walk(self):
        for i in range(self.length-1,0,-1):
            # len,0,-1:::::     4,3,2,1,0,-1
            # len-0 first block move h, 0-1 reverse order me 2nd block
            self.x[i] = self.x[i-1]
            self.y[i] = self.y[i-1]
        
        
        if self.direction == 'left':
            self.x[0] -= SIZE

        if self.direction == 'right':
            self.x[0] += SIZE

        if self.direction == 'up':  
            self.y[0] -= SIZE

        if self.direction == 'down':
            self.y[0] += SIZE

        self.draw()

    def draw(self):
        for i in range(self.length):
            if i == 0:
                self.parent_screen.blit(self.snakeface, (self.x[i], self.y[i]))
            else:
                self.parent_screen.blit(self.block, (self.x[i], self.y[i]))
        pygame.display.flip()

    


class Game:
    def __init__(self, start_level: int = 1):
       pygame.init()
       pygame.mixer.init()

       self.play_background_music()
       self.surface = pygame.display.set_mode((1000, 500))

       # Initialize level and snake; allow starting at higher levels via CLI
       self.level = 1
       self.speed = LEVELS[self.level]["speed"]
       # default apples eaten is 0 -> length 1
       self.snake = snake(self.surface, 1)
       self.snake.draw()
       self.apple = Apple(self.surface)
       self.apple.draw()
       # If start_level > 1, set apples eaten so that level matches
       if start_level and start_level > 1:
           start_level = min(MAX_LEVEL, start_level)
           required_apples = LEVEL_UNLOCK_SCORES.get(start_level, 0)
           # set snake length = apples + 1
           self.snake = snake(self.surface, required_apples + 1)
           self.snake.draw()
           self.update_level()
       else:
           self.update_level()

    def is_collision(self, x1, y1, x2, y2):
        if x1 >= x2 and x1 < x2 + SIZE:
            if y1 >= y2 and y1 < y2 + SIZE:
                return True
        return False
    
    def play_background_music(self):
        music_path = os.path.join(os.path.dirname(__file__), "resources", "bg_music_1.mp3")
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.play(-1)  # Loop indefinitely
    
    def play_sound(self,sound):
        sound = pygame.mixer.Sound(f"resource/{sound}.mp3")

    def render_background(self):
        background_path = os.path.join(os.path.dirname(__file__), "resources", "background.jpg")
        background = pygame.image.load(background_path)
        self.surface.blit(background, (0, 0))

    def is_collision(self, x1, y1, x2, y2):
        return x1 >= x2 and x1 < x2 + SIZE and y1 >= y2 and y1 < y2 + SIZE

    def check_boundary_collision(self):
        head_x = self.snake.x[0]
        head_y = self.snake.y[0]
        return head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 0 or head_y >= SCREEN_HEIGHT


    def play(self):
        self.render_background()
        self.snake.walk()
        self.apple.draw()
        self.display_score()
        pygame.display.flip()
        # apple collision
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            sound_path = os.path.join(os.path.dirname(__file__), "resources", "ding.mp3")
            music=pygame.mixer.Sound(sound_path)
            pygame.mixer.Sound.play(music)
            self.snake.increase_length()
            self.apple.move()
            self.update_level()


            # snake coilision
        for i in range(2, self.snake.length):
            if self.is_collision(self.snake.x[0], self.snake.y[0], self.snake.x[i], self.snake.y[i]): 
                sound_path = os.path.join(os.path.dirname(__file__), "resources", "crush.wav")
                music=pygame.mixer.Sound(sound_path)
                # pygame.mixer.Sound.set_volume(music, 0.5)
                pygame.mixer.Sound.play(music)
                raise Exception("Game_Over")
        # boundary collision
        if self.check_boundary_collision():
            sound_path = os.path.join(os.path.dirname(__file__), "resources", "crush.wav")
            music=pygame.mixer.Sound(sound_path)
            # pygame.mixer.Sound.set_volume(music, 0.5)
            pygame.mixer.Sound.play(music)
            raise Exception("Game_Over")

            
    def display_score(self):
        font = pygame.font.SysFont('arial', 30)
        title = self.get_level_title()
        apples = max(0, self.snake.length - 1)
        score = font.render(f'Score: {apples}  Level: {self.level} ({title})', True, (90, 50, 250))
        self.surface.blit(score, (600, 10))

    def get_level_title(self):
        return LEVELS.get(self.level, {}).get("title", "")

    def update_level(self):
        # Use apples eaten (snake length - 1) to determine unlocked level.
        apples_eaten = max(0, self.snake.length - 1)
        new_level = 1
        # Find highest level unlocked by apples_eaten
        for lvl in range(MAX_LEVEL, 1, -1):
            required = LEVEL_UNLOCK_SCORES.get(lvl, float('inf'))
            if apples_eaten >= required:
                new_level = lvl
                break
        self.level = new_level
        self.speed = LEVELS[self.level]["speed"]

    def display_game_over(self):
        self.render_background()
        font = pygame.font.SysFont('arial', 30)
        line1 = font.render(f"Game is Over! Your score is {self.snake.length}", True, (90, 50, 250)) 
        self.surface.blit(line1, (200, 300))
        line2 = font.render("Press Enter to play again or Escape to exit", True, (90, 50, 250))
        self.surface.blit(line2, (200, 350))

        pygame.display.flip()

        pygame.mixer.music.pause()    
    
        # Check for collision with apple
        # if self.snake.x[0] == self.apple.x and self.snake.y[0] == self.apple.y:
        #     self.snake.length += 1
        #     self.snake.x.append(-1)
    def reset(self):
        self.snake = snake(self.surface, 1)
        self.apple = Apple(self.surface)
        self.level = 1
        self.speed = LEVELS[self.level]["speed"]
        
        
            
    def run(self):
        running = True
        pause = False
        while running:
            for event in pygame.event.get():
            # //startloop
                if event.type == KEYDOWN:
                # if loop
                    if event.key == K_ESCAPE:
                        running = False

                    if event.key == K_RETURN:
                        pygame.mixer.music.unpause()
                        pause = False

                    if not pause:

                        if event.key == K_LEFT:
                            self.snake.move_left()
                        if event.key == K_RIGHT:
                            self.snake.move_right()
                        if event.key == K_UP:
                            self.snake.move_up()
                        if event.key == K_DOWN:
                            self.snake.move_down()
                # if end elif start
                elif event.type == QUIT:
                    running = False
                # elif end
            # for loop end

            try:
                if not pause:
                    self.play()
            except Exception as e:
                self.display_game_over()
                pause = True
                self.reset()

            # self.play()
            time.sleep(self.speed)
        # while loop     end





if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run Snake game')
    parser.add_argument('--start-level', type=int, default=1, help='Start at this level')
    args = parser.parse_args()
    game = Game(start_level=args.start_level)
    game.run()



    
    

#     # loading image in bg using image.load with robust path
#     # import os
#     # block_img_path = os.path.join(os.path.dirname(__file__), "resources", "block.jpg")
#     # block = pygame.image.load(block_img_path).convert()

#     # block_x = 100
#     # block_y = 100
#     # draw_block()

#    # time.sleep(10)
#     # running = True
#     # while running:
#     #     for event in pygame.event.get():
#     #         if event.type == KEYDOWN:
#     #             if event.key == K_ESCAPE:
#     #                 running = False
#     #             elif event.key == K_UP:
#     #                 block_y -= 10
#     #                 draw_block()
#     #             elif event.key == K_DOWN:
#     #                 block_y += 10
#     #                 draw_block()
#     #             elif event.key == K_LEFT:
#     #                 block_x -= 10
#     #                 draw_block()
#     #             elif event.key == K_RIGHT:
#     #                 block_x += 10
#     #                 draw_block()
#     #         elif event.type == QUIT:
#     #             running = False