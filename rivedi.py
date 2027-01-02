import json
import sys

import pygame

from gioco import MercurioEnv

with open(sys.argv[1]) as file:
    dati = json.load(file)

env = MercurioEnv(mappa=dati["mappa"], render_mode="human")
env.reset()
env.render()

for passo in dati["passi"]:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            sys.exit()
    env.step(passo["azione"])
    env.render()

print("Partita", dati["esito"], "in", len(dati["passi"]), "passi")
print("Posizione finale salvata:", dati["passi"][-1]["posizione"])
print("Posizione finale rivista:", env.posizione.tolist())
pygame.time.wait(1000)
env.close()
