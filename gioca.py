import json
import os
from datetime import datetime
from generatore import genera_livello

import pygame

from gioco import MercurioEnv
from livelli import LIVELLO_GRANDE


def salva_replay(mappa, passi, esito):
    os.makedirs("replay", exist_ok=True)
    nome = datetime.now().strftime("replay/%Y-%m-%d_%H-%M-%S.json")
    dati = {"esito": esito, "mappa": mappa, "passi": passi}
    with open(nome, "w") as file:
        json.dump(dati, file, indent=2)
    print(esito, "- salvata in", nome)


#è per testare i livelli generati che si trovano nella cartella dataset 
with open("dataset/levels_train.json", encoding="utf-8") as file:
    livelli = json.load(file)

mappa = livelli[0]["mappa"]

env = MercurioEnv(mappa=mappa, render_mode="human")
obs, info = env.reset()
env.render()
passi = []

aperto = True
while aperto:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            aperto = False

    tasti = pygame.key.get_pressed()
    mossa = 4
    if tasti[pygame.K_UP]:
        mossa = 0
    elif tasti[pygame.K_DOWN]:
        mossa = 1
    elif tasti[pygame.K_LEFT]:
        mossa = 2
    elif tasti[pygame.K_RIGHT]:
        mossa = 3

    obs, reward, finita, troncata, info = env.step(mossa)
    env.render()
    passi.append({
        "azione": mossa,
        "posizione": obs["posizione"].tolist(),
        "velocita": obs["velocita"].tolist(),
        "massa": round(env.massa, 2),
        "ricompensa": reward,
    })

    if finita or troncata:
        if reward == 1:
            esito = "vinta"
        elif troncata:
            esito = "tempo scaduto"
        else:
            esito = "persa"
        salva_replay(env.mappa, passi, esito)
        pygame.time.wait(800)
        obs, info = env.reset()
        passi = []

env.close()
