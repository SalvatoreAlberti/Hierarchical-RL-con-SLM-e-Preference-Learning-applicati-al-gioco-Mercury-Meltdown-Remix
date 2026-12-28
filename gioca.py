import pygame

from gioco import MercurioEnv

env = MercurioEnv(render_mode="human")
obs, info = env.reset()
env.render()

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

    if finita or troncata:
        if reward == 1:
            print("Hai vinto! Massa rimasta:", round(env.massa, 1))
        elif troncata:
            print("Tempo scaduto")
        else:
            print("Hai perso")
        pygame.time.wait(800)
        obs, info = env.reset()

env.close()