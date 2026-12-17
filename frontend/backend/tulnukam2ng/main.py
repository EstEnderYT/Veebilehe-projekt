#Tulnukamäng (Space Invadersi kloon) Tartu Ülikooli programmeerimise kursuse jaoks
#Autor: Madis Markus Lokko
#Veebilehe jaoks kohandanud: Karl Matthias Kulo
#2026

import asyncio
import pygame
from pygame.locals import *
from os import path
import random

#pygame init
pygame.init()
AlienShoot = pygame.USEREVENT + 1
Screen = pygame.display.set_mode((1000,700))
pygame.display.set_caption("Space Invaders")
taimer = pygame.time.Clock()
try:
    Font = pygame.font.Font(path.join(path.dirname(path.abspath(__file__)), 'RETROTECH.ttf'), 30)
except FileNotFoundError:
    Font = pygame.font.SysFont("monospace", 30)
try:
    with open("Scoreboard.txt", "r") as f:
        lines = f.readlines()
        lines.sort(reverse=True)
        ScoreBoard = []
        for l in lines:
            l = l.replace("\n", "")
            ScoreBoard.append(l)
        print(ScoreBoard)
except FileNotFoundError:
    ScoreBoard = []


#mängu algväärtused
def Start():
    global Wave, Points, GameMode, Sprites, Bullets, StartingLives, GameState
    Wave = 1
    Points = 0
    GameMode = "Base" #Base or Alternate
    Sprites = pygame.sprite.Group() #kõik spraidid
    Bullets = [] #kõik kuulid
    StartingLives = 3
    GameState = True #True tulistab tulnukaid, False on vahepeal

# tulnuka klass
class Alien(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.speed = 50
        self.dodge = 10
        self.value = 10  # points
        self.anim = 0
        self.name = "alien"

        self.image = pygame.image.load(f"frontend/backend/tulnukam2ng/sprites/{self.name}{self.anim}.png")
        self.rect = self.image.get_rect()  # pygame pic

        self.dodgetime = pygame.time.get_ticks()
        self.movetime = pygame.time.get_ticks()
        self.direction = 1

    def BasicMove(self):
        dodgetimer = pygame.time.get_ticks() - self.dodgetime
        advancetimer = pygame.time.get_ticks() - self.movetime
        if dodgetimer >= 400:  # 0.4 s
            self.rect.x += self.dodge * self.direction
            self.dodgetime = pygame.time.get_ticks()

            self.anim = int(not bool(self.anim))
            self.image = pygame.image.load(f"frontend/backend/tulnukam2ng/sprites/{self.name}{self.anim}.png")
        if advancetimer >= 19600: # 20 s - 1 move
            self.rect.y += self.speed
            self.direction = self.direction * (-1)
            self.movetime = pygame.time.get_ticks()

class Shooter(Alien):  # tulistaja tulnukas
    def __init__(self):
        super().__init__()
        self.name = "shooter"
        self.value = 20
        self.image = pygame.image.load(f"frontend/backend/tulnukam2ng/sprites/{self.name}{self.anim}.png")
        self.rect = self.image.get_rect()

    def Shoot(self):
        bullet = Bullet(self.rect.x + 20, self.rect.y, 1)
        Bullets.append(bullet)
        Sprites.add(bullet)

class Invader(Shooter):  # palju punkte
    def __init__(self):
        super().__init__()
        self.name = "invader"
        self.value = 50
        self.image = pygame.image.load(f"frontend/backend/tulnukam2ng/sprites/{self.name}{self.anim}.png")
        self.rect = self.image.get_rect()

class Shield(pygame.sprite.Sprite):  # neli kilpi ees
    def __init__(self):
        super().__init__()
        self.hp = 10

        self.stage = []
        for s in range(0,10):
            image = pygame.image.load(f"frontend/backend/tulnukam2ng/sprites/shield{s}.png")
            self.stage.append(image)
        self.stage.reverse()

        self.image = self.stage[self.hp-1]
        self.rect = self.image.get_rect()
        self.rect.y = 500
        self.rect.x = 460

    def TakeDamage(self):
        self.hp -= 1
        if self.hp <= 0:
            self.kill()
        else:
            self.image = self.stage[self.hp - 1]

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.speed = 36
        self.direction = direction
        self.image = pygame.Surface([5,20])
        pygame.draw.rect(self.image, (255,255,255), pygame.Rect(0,0,5,20))
        self.rect = self.image.get_rect()
        self.rect.x, self.rect.y = x, y

    def Move(self):
        self.rect.y += self.speed*self.direction
        if (self.rect.y <= -10) or (self.rect.y >= 710):
            self.kill()
    def Kill(self, aliens):
        for alien in aliens:
            if alien in Sprites:
                if self.rect.colliderect(alien.rect):
                    alien.kill()
                    self.kill()
                    global Points, Aliens, Shooters
                    Points += alien.value*Wave
                    if alien in Shooters:
                        Shooters.remove(alien)
                    Aliens.remove(alien)
                    break
    def Damage(self, shields):
        for shield in shields:
            if shield in Sprites:
                if self.rect.colliderect(shield.rect):
                    shield.TakeDamage()
                    self.kill()
                    break

class Player(pygame.sprite.Sprite):  # mängija info
    def __init__(self):
        super().__init__()
        self.hp = StartingLives
        self.speed = 12
        self.reload = 300
        self.reloadtime = pygame.time.get_ticks()

        self.image = pygame.image.load("frontend/backend/tulnukam2ng/sprites/player.png")
        self.rect = self.image.get_rect()
        self.rect.y = 620
        self.rect.x = 460

    def Move(self, direction):
        self.rect.x += self.speed * direction
        self.rect.x = max(min(910, self.rect.x), 10) # wery cool boundary thingy

    def Shoot(self):
        checkreload = pygame.time.get_ticks() - self.reloadtime
        if checkreload >= self.reload:
            bullet = Bullet(self.rect.x+40, self.rect.y, -1)
            Bullets.append(bullet)
            Sprites.add(bullet)
            self.reloadtime = pygame.time.get_ticks()

    def GetHit(self, bullet):
        if self.rect.colliderect(bullet.rect):
            bullet.kill()
            self.hp -= 1
            Screen.fill((255,0,0))
            Sprites.update()
            Sprites.draw(Screen)
            DrawLives(player)
            pygame.display.flip()
            pygame.time.wait(1000)
            for bullet in Bullets:
                bullet.kill()

            if self.hp <= 0:
                EndGame()

button = pygame.Surface((180,50))
pygame.draw.rect(button, (0, 255, 0), pygame.Rect(0, 0, 200, 100))
buttonrect = button.get_rect()
buttonrect.x = 420
buttonrect.y = 250
playagainbtn = (button, buttonrect)

def FirstScreen():
    global GameState, playagainbtn
    GameState = False
    Screen.fill((0,0,0))
    Screen.blit(Font.render("SPACE INVADERS", 1, (0,255,0)), (380,140))
    Screen.blit(playagainbtn[0], playagainbtn[1])
    Screen.blit(Font.render("  Play", 1, (0, 0, 0)), (460,266))
    pygame.display.flip()

def EndGame():
    global GameState, playagainbtn
    GameState = False
    Screen.fill((0,0,0))
    for sprite in Sprites:
        sprite.kill()

    p = str(Points)
    while len(p) <= 6:
        p = "0"+p
    ScoreBoard.append(p)
    ScoreBoard.sort(reverse=True)
    print(ScoreBoard)
    with open("Scoreboard.txt", "w") as f:
        for l in ScoreBoard:
            f.write(l+"\n")

    Screen.blit(Font.render("Game Over!", 1, (0,255,0)), (420,170))
    PointCounter((450,200))
    Screen.blit(playagainbtn[0], playagainbtn[1])
    Screen.blit((Font.render("Play again", 1, (0,0,0))), (430,266))

    Screen.blit(Font.render("High Scores", 1, (0,255,0)), (420, 310))
    i = 0
    for l in ScoreBoard[:5]:
        Screen.blit(Font.render(l, 1, (0,255,0)), (425, 360+(i*20)))
        i+=1
    pygame.display.flip()

def PointCounter(loc=(0,0)):
    p = str(Points)
    while len(p) <= 6:
        p = "0"+p
    label = Font.render(p, 1, (0,255,0))
    Screen.blit(label, loc)


def BuildShields():
    shields = []
    for i in range(4):
        s = Shield()
        s.rect.x = 150+(i*200)
        Sprites.add(s)
        shields.append(s)
    return shields

def BuildAttack(GameMode):
    aliens = []
    shooters = []
    if GameMode == "Base":
        for i in range(5):
            for j in range(10):
                a = Alien() if i>2 else Shooter() if i>0 else Invader()
                a.rect.x = 10 + (j*50)
                a.rect.y = 30 + (i*50)
                Sprites.add(a)
                aliens.append(a)
                if i<3:
                    shooters.append(a)
    return aliens, shooters

def DrawLives(player):
    for l in range(player.hp):
        img = player.image
        img = pygame.transform.smoothscale(img, (40, 25))
        Screen.blit(img, (955-(l*45),5))

FirstScreen()
async def main():
    print("MAIN STARTED")
    global AlienShoot, Wave, Points, Aliens, Shooters, Shields, player
    while True:
        if GameState:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
    
                elif event.type == KEYDOWN:
                    if event.key == K_SPACE:
                        player.Shoot()
    
                elif event.type == AlienShoot:
                    try:
                        shooter = random.choice(Shooters)
                        shooter.Shoot()
    
                        pygame.time.set_timer(AlienShoot, random.randint(1000, 4000), loops=1)
                    except IndexError:
                        pass
    
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.Move(-1)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.Move(1)
    
            if not Aliens:
                Wave += 1
                Points += 10000
                Aliens, Shooters = BuildAttack("Base")
    
    
            Screen.fill((0, 0, 0))
    
            Sprites.update()
            Sprites.draw(Screen)
            DrawLives(player)
            PointCounter()
            pygame.display.flip()
    
            for alien in Aliens:
                alien.BasicMove()
                for shield in Shields:
                    if shield.rect.colliderect(alien.rect):
                        Screen.fill((255, 0, 0))
                        Sprites.update()
                        Sprites.draw(Screen)
                        player.hp = 0
                        DrawLives(player)
                        pygame.time.wait(1000)
                        EndGame()
    
            for bullet in Bullets:
                if bullet in Sprites:
                    bullet.Move()
                    if bullet.direction == -1:
                        bullet.Kill(Aliens)
                    elif bullet.direction == 1:
                        player.GetHit(bullet)
                    bullet.Damage(Shields)
    
        else:
            for event in pygame.event.get():
                print("EVENT:", event.type, getattr(event, "key", None))
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse = pygame.mouse.get_pos()
                    if playagainbtn[1].collidepoint(mouse):
                        Start()
                        Aliens, Shooters = BuildAttack("Base")
                        Shields = BuildShields()
                        player = Player()
                        Sprites.add(player)
                        pygame.time.set_timer(AlienShoot, random.randint(1000, 4000), loops=1)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        Start()
                        Aliens, Shooters = BuildAttack("Base")
                        Shields = BuildShields()
                        player = Player()
                        Sprites.add(player)
                        pygame.time.set_timer(AlienShoot, random.randint(1000, 4000), loops=1)

        pygame.display.flip()
        await asyncio.sleep(0)
        taimer.tick(30)
asyncio.run(main())