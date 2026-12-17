#Juustumäng (Pac-Mani kloon) Tartu Ülikooli programmeerimise kursuse jaoks
#Autor: Karl Matthias Kulo
#2026
#Kasutatud TI-abiline: Google Gemini
#YouTube'i kanali LeMaster Tech video ,,How to Make Pac-Man in Python!'' (25.10.2022) põhjal tehtud kood

import asyncio
import pygame
from os import path
from math import pi

pygame.init()

aknaSuurus = (600, 650) #Pac-man on originaalselt ruudukujulisel aknal, kuid kõrguse suurendamine 50 piksli võrra lisab ruumi skoori ja muu jaoks.
aken = pygame.display.set_mode(aknaSuurus)
taimer = pygame.time.Clock()
font = pygame.font.Font(path.join(path.dirname(path.abspath(__file__)), 'RETROTECH.ttf'), 30)
paaniW = aknaSuurus[0] // 30 #Pac-mani paanide mõõdud on 30x32 pikslit. Täisarvuline jagamine tagab, et iga paan joonistatakse täisarvulistel koordinaatidel.
paaniH = (aknaSuurus[1] - 50) // 32 #Lahutame akna kõrgusest 50 pikslit, et säilitada leveli ruudu kuju.
liikumine = False
käivitusTaimer = 0

#Leveli maatriks, kus iga number tähistab erikujulisi seinu, tühjust ja muid vajalike paane.
level = [
[6, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5],
[3, 6, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 6, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 3, 1, 6, 4, 4, 5, 1, 6, 4, 4, 4, 5, 1, 3, 3, 1, 6, 4, 4, 4, 5, 1, 6, 4, 4, 5, 1, 3, 3],
[3, 3, 2, 3, 0, 0, 3, 1, 3, 0, 0, 0, 3, 1, 3, 3, 1, 3, 0, 0, 0, 3, 1, 3, 0, 0, 3, 2, 3, 3],
[3, 3, 1, 7, 4, 4, 8, 1, 7, 4, 4, 4, 8, 1, 7, 8, 1, 7, 4, 4, 4, 8, 1, 7, 4, 4, 8, 1, 3, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 3, 1, 6, 4, 4, 5, 1, 6, 5, 1, 6, 4, 4, 4, 4, 4, 4, 5, 1, 6, 5, 1, 6, 4, 4, 5, 1, 3, 3],
[3, 3, 1, 7, 4, 4, 8, 1, 3, 3, 1, 7, 4, 4, 5, 6, 4, 4, 8, 1, 3, 3, 1, 7, 4, 4, 8, 1, 3, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 7, 4, 4, 4, 4, 5, 1, 3, 7, 4, 4, 5, 0, 3, 3, 0, 6, 4, 4, 8, 3, 1, 6, 4, 4, 4, 4, 8, 3],
[3, 0, 0, 0, 0, 0, 3, 1, 3, 6, 4, 4, 8, 0, 7, 8, 0, 7, 4, 4, 5, 3, 1, 3, 0, 0, 0, 0, 0, 3],
[3, 0, 0, 0, 0, 0, 3, 1, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3, 1, 3, 0, 0, 0, 0, 0, 3],
[8, 0, 0, 0, 0, 0, 3, 1, 3, 3, 0, 6, 4, 4, 9, 9, 4, 4, 5, 0, 3, 3, 1, 3, 0, 0, 0, 0, 0, 7],
[4, 4, 4, 4, 4, 4, 8, 1, 7, 8, 0, 3, 0, 0, 0, 0, 0, 0, 3, 0, 7, 8, 1, 7, 4, 4, 4, 4, 4, 4],
[0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
[4, 4, 4, 4, 4, 4, 5, 1, 6, 5, 0, 3, 0, 0, 0, 0, 0, 0, 3, 0, 6, 5, 1, 6, 4, 4, 4, 4, 4, 4],
[5, 0, 0, 0, 0, 0, 3, 1, 3, 3, 0, 7, 4, 4, 4, 4, 4, 4, 8, 0, 3, 3, 1, 3, 0, 0, 0, 0, 0, 6],
[3, 0, 0, 0, 0, 0, 3, 1, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3, 1, 3, 0, 0, 0, 0, 0, 3],
[3, 0, 0, 0, 0, 0, 3, 1, 3, 3, 0, 6, 4, 4, 4, 4, 4, 4, 5, 0, 3, 3, 1, 3, 0, 0, 0, 0, 0, 3],
[3, 6, 4, 4, 4, 4, 8, 1, 7, 8, 0, 7, 4, 4, 5, 6, 4, 4, 8, 0, 7, 8, 1, 7, 4, 4, 4, 4, 5, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 3, 1, 6, 4, 4, 5, 1, 6, 4, 4, 4, 5, 1, 3, 3, 1, 6, 4, 4, 4, 5, 1, 6, 4, 4, 5, 1, 3, 3],
[3, 3, 1, 7, 4, 5, 3, 1, 7, 4, 4, 4, 8, 1, 7, 8, 1, 7, 4, 4, 4, 8, 1, 3, 6, 4, 8, 1, 3, 3],
[3, 3, 2, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3, 1, 1, 2, 3, 3],
[3, 7, 4, 5, 1, 3, 3, 1, 6, 5, 1, 6, 4, 4, 4, 4, 4, 4, 5, 1, 6, 5, 1, 3, 3, 1, 6, 4, 8, 3],
[3, 6, 4, 8, 1, 7, 8, 1, 3, 3, 1, 7, 4, 4, 5, 6, 4, 4, 8, 1, 3, 3, 1, 7, 8, 1, 7, 4, 5, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 3, 1, 6, 4, 4, 4, 4, 8, 7, 4, 4, 5, 1, 3, 3, 1, 6, 4, 4, 8, 7, 4, 4, 4, 4, 5, 1, 3, 3],
[3, 3, 1, 7, 4, 4, 4, 4, 4, 4, 4, 4, 8, 1, 7, 8, 1, 7, 4, 4, 4, 4, 4, 4, 4, 4, 8, 1, 3, 3],
[3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3],
[3, 7, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 8, 3],
[7, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 8]
]

#Leveli info
seinaVärv = 'burlywood4'
punktiVärv = 'goldenrod1'
põrandaVärv = (64, 54, 46)

#Mängija info
mängijaX = 300 #Algkoordinaadid
mängijaY = 335
mängijaSuund = 0 #0: paremale, 1: üles, 2: vasakule, 3: alla
pöörataVõib = [False, False, False, False] #Kuhu mängija pöörata võib antud hetkel.
mängijaSuunaKäsk = 0
mängijaKiirus = 2
skoor = 0
elud = 3

#Roti info (stardib väljaspool kasti avatud koridoris ja jälitab)
rotiX = 310
rotiY = 225
rotiSuund = 0
rottSurnud = False
rottKastis = False

#Hiire info (jälitab)
hiireX = 290
hiireY = 270
hiireSuund = 2
hiirSurnud = False
hiirKastis = True

#Mügri info (jälitab)
mügriX = 310
mügriY = 270
mügriSuund = 0
mügriSurnud = False
mügriKastis = True

#Orava info (ei jälita vaikimisi)
oravX = 330
oravY = 270
oravaSuund = 2
oravSurnud = False
oravKastis = True

#Näriliste info
sihid = ((mängijaX, mängijaY), (mängijaX, mängijaY), (mängijaX, mängijaY), (60, 60))
närilisteKiirus = 2

#Staatusefektide info
loits = False #Laseb juustul närilisi süüa.
loitsuTaimer = 0
söödudNärilised = [False, False, False, False]


class Näriline:
    def __init__(self, x, y, siht, kiirus, suund, surnud, kastis, id, värv):
        self.x = x
        self.y = y
        self.siht = siht
        self.kiirus = kiirus
        self.suund = suund
        self.surnud = surnud
        self.kastis = kastis
        self.id = id
        self.värv = värv
        self.pöörded, self.kastis = self.kontrolliPõrkeid()
        self.rect = self.joonista()

    def kontrolliPõrkeid(self):

        pöörded = [False, False, False, False]
        self.kastis = True
        puhver = 8
        veerg = self.x // paaniW
        rida = self.y // paaniH

        if 0 <= rida < len(level) and 0 <= veerg < len(level[0]):
            if level[rida][(self.x + puhver) // paaniW] < 3 or level[rida][(self.x + puhver) // paaniW] == 9:
                pöörded[0] = True
            if level[(self.y - puhver) // paaniH][veerg] < 3 or level[(self.y - puhver) // paaniH][veerg] == 9:
                pöörded[1] = True
            if level[rida][(self.x - puhver) // paaniW] < 3 or level[rida][(self.x - puhver) // paaniW] == 9:
                pöörded[2] = True
            if level[(self.y + puhver) // paaniH][veerg] < 3 or level[(self.y + puhver) // paaniH][veerg] == 9:
                pöörded[3] = True
        else:
            pöörded[0] = True
            pöörded[2] = True

        kastis = (0 <= rida < len(level) and 0 <= veerg < len(level[0]) and 13 <= rida <= 16 and 11 <= veerg <= 18)
        return pöörded, kastis

    def liigu(self):
        self.pöörded, self.kastis = self.kontrolliPõrkeid()

        if self.suund == 0 and self.pöörded[0]:
            self.x += self.kiirus
        elif self.suund == 1 and self.pöörded[1]:
            self.y -= self.kiirus
        elif self.suund == 2 and self.pöörded[2]:
            self.x -= self.kiirus
        elif self.suund == 3 and self.pöörded[3]:
            self.y += self.kiirus
        else:
            for s in range(4):
                if self.pöörded[s]:
                    self.suund = s
                    break

        if self.x > aknaSuurus[0]:
            self.x = 0
        elif self.x < 0:
            self.x = aknaSuurus[0]

    def joonista(self):

        global aken
        x, y = self.x, self.y
        värv = self.värv

        if self.suund == 0:  # paremale
            tipp = (x + 15, y)
            p1, p2 = (x - 10, y - 10), (x - 10, y + 10)
            k1, k2 = (x - 12, y - 10), (x - 12, y + 10)
        elif self.suund == 1:  # üles
            tipp = (x, y - 15)
            p1, p2 = (x - 10, y + 10), (x + 10, y + 10)
            k1, k2 = (x - 10, y + 12), (x + 10, y + 12)
        elif self.suund == 2:  # vasakule
            tipp = (x - 15, y)
            p1, p2 = (x + 10, y - 10), (x + 10, y + 10)
            k1, k2 = (x + 12, y - 10), (x + 12, y + 10)
        else:  # alla
            tipp = (x, y + 15)
            p1, p2 = (x - 10, y - 10), (x + 10, y - 10)
            k1, k2 = (x - 10, y - 12), (x + 10, y - 12)

        if (not loits and not self.surnud) or (söödudNärilised[self.id] and loits and not self.surnud):
            pygame.draw.circle(aken, värv, k1, 5)
            pygame.draw.circle(aken, värv, k2, 5)
            pygame.draw.polygon(aken, värv, [tipp, p1, p2])
            pygame.draw.circle(aken, 'black', tipp, 3)

        elif loits and not self.surnud and not söödudNärilised[self.id]:
            pygame.draw.circle(aken, 'cyan', k1, 5)
            pygame.draw.circle(aken, 'cyan', k2, 5)
            pygame.draw.polygon(aken, 'cyan', [tipp, p1, p2])
            pygame.draw.circle(aken, 'black', tipp, 3)

        else:
            pygame.draw.circle(aken, 'white', k1, 5)
            pygame.draw.circle(aken, 'white', k2, 5)
            pygame.draw.circle(aken, 'black', k1, 1)
            pygame.draw.circle(aken, 'black', k2, 1)

        näriliseRect = pygame.rect.Rect((x - 18, y - 18), (36, 36))
        return näriliseRect


def joonistaLevel(level): #Joonistab maatriksi järgi leveli.

    global aknaSuurus, aken, seinaVärv, punktiVärv, paaniW, paaniH

    for i in range(len(level)):
        for j in range(len(level[i])):
                
                x = j * paaniW
                y = i * paaniH
                paaniXK = x + paaniW / 2 #Paani keskpunkti X-koordinaat.
                paaniYK = y + paaniH / 2 #Paani keskpunkti Y-koordinaat.
                paaniXR = x - paaniW / 2 #X-koordinaat kaare joonistamiseks paani sees.
                paaniYR = y - paaniH / 2 #Y-koordinaat kaare joonistamiseks paani sees.
                kraad90 = pi / 2
                kraad270 = pi * 3 / 2

                if level[i][j] == 1:
                    pygame.draw.circle(aken, punktiVärv, (paaniXK, paaniYK), 4) #Joonistab antud koordinaatidele ringi.

                elif level[i][j] == 2:
                    pygame.draw.circle(aken, punktiVärv, (paaniXK, paaniYK), 10)

                elif level[i][j] == 3:
                    pygame.draw.line(aken, seinaVärv, (paaniXK, y), (paaniXK, y + paaniH), 3) #Joonistab antud koordinaatide vahele joone.

                elif level[i][j] == 4:
                    pygame.draw.line(aken, seinaVärv, (x, paaniYK), (x + paaniW, paaniYK), 3)

                elif level[i][j] == 5:
                    pygame.draw.arc(aken, seinaVärv, (paaniXR, paaniYK, paaniW, paaniH), 0,  kraad90, 3) #Joonistab kaare antud radiaanide vahemikus. Kaar jääb sellise ristküliku sisse, millele on antud koordinaadid ning kõrguse ja laiuse väärtused.

                elif level[i][j] == 6:
                    pygame.draw.arc(aken, seinaVärv, (paaniXK, paaniYK, paaniW, paaniH), kraad90,  pi, 3)

                elif level[i][j] == 7:
                    pygame.draw.arc(aken, seinaVärv, (paaniXK, paaniYR, paaniW, paaniH), pi,  kraad270, 3)

                elif level[i][j] == 8:
                    pygame.draw.arc(aken, seinaVärv, (paaniXR, paaniYR, paaniW, paaniH), kraad270,  2 * pi, 3)

                elif level[i][j] == 9:
                    pygame.draw.line(aken, punktiVärv, (x, paaniYK), (x + paaniW, paaniYK), 3)


def joonistaMängija(): #Joonistab mängija.

    global aken, mängijaX, mängijaY, mängijaSuund, põrandaVärv, punktiVärv

    pygame.draw.circle(aken, 'yellow', (mängijaX, mängijaY), 15) #Joonistab mängija keha.

    if mängijaSuund == 0:
        pygame.draw.polygon(aken, põrandaVärv, [(mängijaX, mängijaY), (mängijaX + 15, mängijaY - 10), (mängijaX + 15, mängijaY + 10)]) #Joonistab mängija suu.
        pygame.draw.circle(aken, punktiVärv, (mängijaX - 7, mängijaY), 3) #Joonistab juustuaugu.
        pygame.draw.circle(aken, punktiVärv, (mängijaX - 5, mängijaY - 8), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX + 2, mängijaY + 5), 3)

    elif mängijaSuund == 1:
        pygame.draw.polygon(aken, põrandaVärv, [(mängijaX, mängijaY), (mängijaX - 10, mängijaY - 15), (mängijaX + 10, mängijaY - 15)])
        pygame.draw.circle(aken, punktiVärv, (mängijaX, mängijaY + 7), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX - 8, mängijaY + 5), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX + 5, mängijaY - 2), 3)

    elif mängijaSuund == 2:
        pygame.draw.polygon(aken, põrandaVärv, [(mängijaX, mängijaY), (mängijaX - 15, mängijaY - 10), (mängijaX - 15, mängijaY + 10)])
        pygame.draw.circle(aken, punktiVärv, (mängijaX + 7, mängijaY), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX + 5, mängijaY + 8), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX - 2, mängijaY - 5), 3)

    else:
        pygame.draw.polygon(aken, põrandaVärv, [(mängijaX, mängijaY), (mängijaX - 10, mängijaY + 15), (mängijaX + 10, mängijaY + 15)])
        pygame.draw.circle(aken, punktiVärv, (mängijaX, mängijaY - 7), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX + 8, mängijaY - 5), 3)
        pygame.draw.circle(aken, punktiVärv, (mängijaX - 5, mängijaY + 2), 3)


def joonistaNärilised(närilised): #Joonistab kõik närilised.
    for n in närilised:
        n.joonista()


def joonistaMuu():

    global aken, font, skoor, loits, elud

    skooritekst = font.render(f'Skoor: {skoor}', False, 'white')
    aken.blit(skooritekst, (10, 600))

    if loits:
        pygame.draw.circle(aken, 'blue', (450, 620), 15) #Näitab, kas loits on aktiivne.

    for i in range(elud):
        pygame.draw.circle(aken, 'red', (500 + i * 30, 620), 10) #Joonistab elud.


def kontrolliAsukohta(x, y): #Kontrollib, kuhu mängija saab pöörata asukohas.

    global paaniW, paaniH, mängijaSuund
    pöörded = [False, False, False, False]
    puhver = 10
    veerg = int(x // paaniW)
    rida = int(y // paaniH)
    keskX = veerg * paaniW + paaniW // 2
    keskY = rida * paaniH + paaniH // 2

    def ruutLäbitav(r, v):
        if r < 0 or r >= len(level):
            return False
        if v < 0 or v >= len(level[0]):
            return True # Tunneli otsad vasakul ja paremal on avatud
        return level[r][v] < 3

    if 0 <= rida < len(level) and 0 <= veerg < len(level[0]):
        if mängijaSuund == 0:
            if ruutLäbitav(rida, int((x + puhver) // paaniW)):
                pöörded[0] = True
            if ruutLäbitav(rida, int((x - puhver) // paaniW)):
                pöörded[2] = True

        elif mängijaSuund == 1:
            if ruutLäbitav(int((y - puhver) // paaniH), veerg):
                pöörded[1] = True
            if ruutLäbitav(int((y + puhver) // paaniH), veerg):
                pöörded[3] = True

        elif mängijaSuund == 2:
            if ruutLäbitav(rida, int((x - puhver) // paaniW)):
                pöörded[2] = True
            if ruutLäbitav(rida, int((x + puhver) // paaniW)):
                pöörded[0] = True

        elif mängijaSuund == 3:
            if ruutLäbitav(int((y + puhver) // paaniH), veerg):
                pöörded[3] = True
            if ruutLäbitav(int((y - puhver) // paaniH), veerg):
                pöörded[1] = True

        if mängijaSuund in (1, 3) and abs(y - keskY) <= 4:
            if ruutLäbitav(rida, veerg + 1):
                pöörded[0] = True
            if ruutLäbitav(rida, veerg - 1):
                pöörded[2] = True

        if mängijaSuund in (0, 2) and abs(x - keskX) <= 4:
            if ruutLäbitav(rida - 1, veerg):
                pöörded[1] = True
            if ruutLäbitav(rida + 1, veerg):
                pöörded[3] = True
    else:
        pöörded[0] = True
        pöörded[2] = True

    return pöörded


def liigutaMängijat(x, y): #Liigutab mängijat.

    global mängijaSuund, pöörataVõib, mängijaKiirus

    if mängijaSuund == 0 and pöörataVõib[0]:
        x += mängijaKiirus

    elif mängijaSuund == 1 and pöörataVõib[1]:
        y -= mängijaKiirus

    elif mängijaSuund == 2 and pöörataVõib[2]:
        x -= mängijaKiirus

    elif mängijaSuund == 3 and pöörataVõib[3]:
        y += mängijaKiirus

    return x, y


def kontrolliPõrkeid(skoor, loits, loitsuTaimer, söödudNärilised): #Kontrollib, kas mängija on põrganud millegagi kokku.

    global mängijaX, mängijaY, paaniW, paaniH, level

    rida = int(mängijaY // paaniH)
    veerg = int(mängijaX // paaniW)

    if 0 < mängijaX < aknaSuurus[0] - paaniW and 0 <= rida < len(level) and 0 <= veerg < len(level[0]):
        if level[rida][veerg] == 1: #Mängija põrkub punktidega ja sööb need ära.
            level[rida][veerg] = 0
            skoor += 10

        elif level[rida][veerg] == 2: #Suured punktid annavad loitsu ja rohkem punkte.
            level[rida][veerg] = 0
            skoor += 50
            loits = True
            loitsuTaimer = 0
            söödudNärilised = [False, False, False, False]

    return skoor, loits, loitsuTaimer, söödudNärilised


async def main(): #Põhitsükkel

    global taimer, mängijaSuund, pöörataVõib, mängijaSuunaKäsk, mängijaX, mängijaY, skoor, loits, loitsuTaimer, söödudNärilised, liikumine, käivitusTaimer
    mäng = True

    rott = Näriline(rotiX, rotiY, sihid[0], närilisteKiirus, rotiSuund, rottSurnud, rottKastis, 0, 'darkgray')
    hiir = Näriline(hiireX, hiireY, sihid[1], närilisteKiirus, hiireSuund, hiirSurnud, hiirKastis, 1, 'lightgray')
    mügri= Näriline(mügriX, mügriY, sihid[2], närilisteKiirus, mügriSuund, mügriSurnud, mügriKastis, 2, 'saddlebrown')
    orav = Näriline(oravX, oravY, sihid[3], närilisteKiirus, oravaSuund, oravSurnud, oravKastis, 3, 'orange')

    närilised = [rott, hiir, mügri, orav]

    while mäng:

        #Käivitus
        if käivitusTaimer < 90:
            liikumine = False
            käivitusTaimer += 1
        else:
            liikumine = True

        #Sisendid ja muud juhtumid
        for juhtum in pygame.event.get():
            if juhtum.type == pygame.QUIT:
                mäng = False

            elif juhtum.type == pygame.KEYDOWN:
                if juhtum.key in (pygame.K_RIGHT, pygame.K_d):
                    mängijaSuunaKäsk = 0
                elif juhtum.key in (pygame.K_UP, pygame.K_w):
                    mängijaSuunaKäsk = 1
                elif juhtum.key in (pygame.K_LEFT, pygame.K_a):
                    mängijaSuunaKäsk = 2
                elif juhtum.key in (pygame.K_DOWN, pygame.K_s):
                    mängijaSuunaKäsk = 3

            elif juhtum.type == pygame.KEYUP:
                if (juhtum.key in (pygame.K_RIGHT, pygame.K_d)) and mängijaSuunaKäsk == 0:
                    mängijaSuunaKäsk = mängijaSuund
                elif (juhtum.key in (pygame.K_UP, pygame.K_w)) and mängijaSuunaKäsk == 1:
                    mängijaSuunaKäsk = mängijaSuund
                elif (juhtum.key in (pygame.K_LEFT, pygame.K_a)) and mängijaSuunaKäsk == 2:
                    mängijaSuunaKäsk = mängijaSuund
                elif (juhtum.key in (pygame.K_DOWN, pygame.K_s)) and mängijaSuunaKäsk == 3:
                    mängijaSuunaKäsk = mängijaSuund

        #Mängija liikumine
        skoor, loits, loitsuTaimer, söödudNärilised = kontrolliPõrkeid(skoor, loits, loitsuTaimer, söödudNärilised)
        pöörataVõib = kontrolliAsukohta(mängijaX, mängijaY)
        for i in range(4):
            if mängijaSuunaKäsk == i and pöörataVõib[i]:
                mängijaSuund = i
        if mängijaX > aknaSuurus[0]: #Ekraanilt maha liikumine viib mängija teisele poole levelit.
            mängijaX = 0
        elif mängijaX < 0:
            mängijaX = aknaSuurus[0]
        if liikumine:
            mängijaX, mängijaY = liigutaMängijat(mängijaX, mängijaY)
            for n in närilised:
                n.liigu()

        #Staatusefektid
        if loits and loitsuTaimer < 300:
            loitsuTaimer += 1
        elif loitsuTaimer >= 300:
            loitsuTaimer = 0
            loits = False
            söödudNärilised = [False, False, False, False]

        #Graafika
        aken.fill(põrandaVärv)
        joonistaLevel(level)
        joonistaMängija()
        joonistaNärilised(närilised)
        joonistaMuu()

        #Kaadrivahetus
        pygame.display.flip()
        await asyncio.sleep(0)
        taimer.tick(30)

    pygame.quit()

asyncio.run(main())