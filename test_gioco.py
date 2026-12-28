import numpy as np

from gioco import MercurioEnv


def crea_gioco(x, y):
    env = MercurioEnv()
    env.reset()
    env.posizione = np.array([x, y], dtype=np.float32)
    return env


def test_inerzia():
    env = crea_gioco(0.5, 0.5)
    env.step(3)
    x_prima = env.posizione[0]
    env.step(4)
    assert env.posizione[0] > x_prima


def test_muro_ferma_la_goccia():
    env = crea_gioco(2.5, 0.5)
    for i in range(20):
        env.step(3)
    assert env.posizione[0] < 3
    assert env.velocita[0] == 0


def test_trappola_toglie_massa():
    env = crea_gioco(3.5, 1.5)
    env.step(4)
    assert env.massa == 0.9


def test_cadere_fa_perdere():
    env = crea_gioco(0.5, 1.5)
    obs, reward, terminated, truncated, info = env.step(4)
    assert terminated
    assert reward == -1


def test_uscita_fa_vincere():
    env = crea_gioco(4.5, 4.5)
    obs, reward, terminated, truncated, info = env.step(4)
    assert terminated
    assert reward == 1


def test_tempo_scaduto():
    env = crea_gioco(0.5, 0.5)
    for i in range(200):
        obs, reward, terminated, truncated, info = env.step(4)
    assert truncated
    assert not terminated