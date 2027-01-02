import gymnasium as gym
import numpy as np
import pygame
from gymnasium import spaces


MAPPA_BASE = [
    "S##W.",
    "..#T.",
    "W.##.",
    "...#.",
    "...#E",
]

LATO_MAX = 10
CANALI = [".", "W", "T", "E"]


class MercurioEnv(gym.Env):

    metadata = {"render_modes": ["human"], "render_fps": 20}

    def __init__(self, mappa=None, render_mode=None):
        self.render_mode = render_mode
        self.finestra = None
        self.mappa = mappa if mappa is not None else MAPPA_BASE
        self.action_space = spaces.Discrete(5)
        self.observation_space = spaces.Dict({
            "posizione": spaces.Box(-1, LATO_MAX + 1, shape=(2,), dtype=np.float32),
            "velocita": spaces.Box(-1, 1, shape=(2,), dtype=np.float32),
            "massa": spaces.Box(0, 1, shape=(1,), dtype=np.float32),
            "griglie": spaces.Box(0, 1, shape=(len(CANALI), LATO_MAX, LATO_MAX), dtype=np.float32),
        })

    def _get_obs(self):
        return {
            "posizione": self.posizione.copy(),
            "velocita": self.velocita.copy(),
            "massa": np.array([self.massa], dtype=np.float32),
            "griglie": self.crea_griglie(),
        }

    def crea_griglie(self):
        griglie = np.zeros((len(CANALI), LATO_MAX, LATO_MAX), dtype=np.float32)
        for riga in range(LATO_MAX):
            for colonna in range(LATO_MAX):
                cella = self.tipo_cella(colonna, riga)
                if cella in CANALI:
                    griglie[CANALI.index(cella), riga, colonna] = 1
        return griglie

    def trova_partenza(self):
        for riga in range(len(self.mappa)):
            for colonna in range(len(self.mappa[0])):
                if self.mappa[riga][colonna] == "S":
                    return [colonna + 0.5, riga + 0.5]
        raise ValueError("Nella mappa manca la partenza S")

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.posizione = np.array(self.trova_partenza(), dtype=np.float32)
        self.velocita = np.array([0, 0], dtype=np.float32)
        self.massa = 1.0
        self.passi = 0
        self.direzione = np.array([0, 0], dtype=np.float32)
        self.inclinazione = np.array([0, 0], dtype=np.float32)
        return self._get_obs(), {}

    def tipo_cella(self, x, y):
        if x < 0 or y < 0 or y >= len(self.mappa) or x >= len(self.mappa[0]):
            return "."
        return self.mappa[int(y)][int(x)]

    def step(self, action):
        direzioni = [(0, -1), (0, 1), (-1, 0), (1, 0), (0, 0)]
        spinta = np.array(direzioni[action], dtype=np.float32)
        self.direzione = spinta

        self.velocita = (self.velocita + 0.05 * spinta) * 0.9
        self.velocita = np.clip(self.velocita, -0.3, 0.3)

        for asse in range(2):
            nuova = self.posizione.copy()
            nuova[asse] += self.velocita[asse]
            if self.tipo_cella(nuova[0], nuova[1]) == "W":
                self.velocita[asse] = 0
            else:
                self.posizione = nuova

        self.passi += 1
        cella = self.tipo_cella(self.posizione[0], self.posizione[1])
        if cella == "T":
            self.massa = max(0.0, self.massa - 0.1)

        vinto = cella == "E"
        perso = cella == "." or self.massa < 0.5
        reward = 0
        if perso:
            reward = -1
        elif vinto:
            reward = 1

        terminated = vinto or perso
        truncated = self.passi >= 200 and not terminated
        return self._get_obs(), reward, terminated, truncated, {}

    def calcola_zoom(self):
        return 5 / max(len(self.mappa), len(self.mappa[0]), 5)

    def proietta(self, x, y, altezza):
        dx = x - len(self.mappa[0]) / 2
        dy = y - len(self.mappa) / 2
        altezza = altezza - 0.18 * (self.inclinazione[0] * dx + self.inclinazione[1] * dy)
        zoom = self.calcola_zoom()
        scala = 100 * zoom * (1 + 0.06 * zoom * dy)
        schermo_x = 350 + dx * scala
        schermo_y = 290 + (dy * 70 - altezza * 80) * zoom
        return (int(schermo_x), int(schermo_y))

    def disegna_blocco(self, colonna, riga, altezza, colore):
        x1, x2 = colonna, colonna + 1
        y1, y2 = riga, riga + 1
        sotto = -0.35

        lato_scuro = [c * 0.45 for c in colore]
        fronte_scuro = [c * 0.65 for c in colore]
        for x in (x1, x2):
            fianco = [
                self.proietta(x, y1, altezza), self.proietta(x, y2, altezza),
                self.proietta(x, y2, sotto), self.proietta(x, y1, sotto),
            ]
            pygame.draw.polygon(self.finestra, lato_scuro, fianco)

        fronte = [
            self.proietta(x1, y2, altezza), self.proietta(x2, y2, altezza),
            self.proietta(x2, y2, sotto), self.proietta(x1, y2, sotto),
        ]
        pygame.draw.polygon(self.finestra, fronte_scuro, fronte)

        sopra = [
            self.proietta(x1, y1, altezza), self.proietta(x2, y1, altezza),
            self.proietta(x2, y2, altezza), self.proietta(x1, y2, altezza),
        ]
        pygame.draw.polygon(self.finestra, colore, sopra)
        pygame.draw.polygon(self.finestra, fronte_scuro, sopra, 2)

    def disegna_goccia(self):
        x, y = self.proietta(self.posizione[0], self.posizione[1], 0)
        raggio = int(28 * self.massa * self.calcola_zoom())
        ombra = (x - raggio, y - raggio // 3, raggio * 2, raggio)
        pygame.draw.ellipse(self.finestra, (25, 30, 45), ombra)
        centro_y = y - int(raggio * 0.7)
        pygame.draw.circle(self.finestra, (130, 138, 155), (x, centro_y), raggio)
        pygame.draw.circle(self.finestra, (195, 202, 215), (x - raggio // 8, centro_y - raggio // 8), int(raggio * 0.8))
        pygame.draw.circle(self.finestra, (255, 255, 255), (x - raggio // 3, centro_y - raggio // 3), raggio // 5)

    def render(self):
        if self.render_mode != "human":
            return
        if self.finestra is None:
            pygame.init()
            self.finestra = pygame.display.set_mode((700, 600))
            self.orologio = pygame.time.Clock()

        self.inclinazione = self.inclinazione + 0.2 * (self.direzione - self.inclinazione)

        colori = {
            "#": (90, 120, 165),
            "S": (90, 120, 165),
            "W": (175, 130, 85),
            "T": (205, 65, 65),
            "E": (70, 190, 110),
        }
        riga_goccia = min(max(int(self.posizione[1]), 0), len(self.mappa) - 1)

        self.finestra.fill((15, 15, 28))
        for riga in range(len(self.mappa)):
            for colonna in range(len(self.mappa[0])):
                cella = self.mappa[riga][colonna]
                if cella == ".":
                    continue
                altezza = 0.45 if cella == "W" else 0
                self.disegna_blocco(colonna, riga, altezza, colori[cella])
            if riga == riga_goccia:
                self.disegna_goccia()

        pygame.display.flip()
        self.orologio.tick(self.metadata["render_fps"])

    def close(self):
        if self.finestra is not None:
            pygame.quit()
            self.finestra = None
