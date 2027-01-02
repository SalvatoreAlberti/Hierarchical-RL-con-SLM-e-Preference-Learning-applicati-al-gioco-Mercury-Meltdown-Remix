import numpy as np

from gioco import CANALI, LATO_MAX, MercurioEnv
from livelli import LIVELLO_GRANDE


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


def test_partenza_letta_dalla_mappa():
    env = MercurioEnv(mappa=["E##", "..S"])
    env.reset()
    assert env.posizione.tolist() == [2.5, 1.5]


def test_griglie():
    env = MercurioEnv()
    obs, info = env.reset()
    trappole = obs["griglie"][CANALI.index("T")]
    assert trappole.sum() == 1
    assert trappole[1, 3] == 1


def test_griglie_stessa_misura_con_mappe_diverse():
    obs_base, info = MercurioEnv().reset()
    obs_grande, info = MercurioEnv(mappa=LIVELLO_GRANDE).reset()
    assert obs_base["griglie"].shape == (len(CANALI), LATO_MAX, LATO_MAX)
    assert obs_base["griglie"].shape == obs_grande["griglie"].shape
