import random

from gioco import LATO_MAX

LATO_MIN = 5
DIREZIONI = [(0, -1), (0, 1), (-1, 0), (1, 0)]


def caselle_vicine(x, y, larghezza, altezza):
    vicine = []
    for dx, dy in DIREZIONI:
        if 0 <= x + dx < larghezza and 0 <= y + dy < altezza:
            vicine.append((x + dx, y + dy))
    return vicine


def crea_percorso(rng, larghezza, altezza, lunghezza):
    while True:
        percorso = [(rng.randrange(larghezza), rng.randrange(altezza))]
        while len(percorso) < lunghezza:
            x, y = percorso[-1]
            possibili = []
            for casella in caselle_vicine(x, y, larghezza, altezza):
                attorno = caselle_vicine(casella[0], casella[1], larghezza, altezza)
                toccate = [c for c in attorno if c in percorso]
                if casella not in percorso and len(toccate) == 1:
                    possibili.append(casella)
            if not possibili:
                break
            percorso.append(rng.choice(possibili))
        if len(percorso) == lunghezza:
            return percorso


def genera_livello(seed):
    rng = random.Random(seed)
    larghezza = rng.randint(LATO_MIN, LATO_MAX)
    altezza = rng.randint(LATO_MIN, LATO_MAX)
    lunghezza = rng.randint(max(larghezza, altezza), larghezza + altezza)
    percorso = crea_percorso(rng, larghezza, altezza, lunghezza)

    griglia = [["."] * larghezza for riga in range(altezza)]
    for x, y in percorso:
        griglia[y][x] = "#"
        if rng.random() < 0.3:
            for vx, vy in caselle_vicine(x, y, larghezza, altezza):
                griglia[vy][vx] = "#"

    x, y = percorso[0]
    griglia[y][x] = "S"
    x, y = percorso[-1]
    griglia[y][x] = "E"
    return ["".join(riga) for riga in griglia]


if __name__ == "__main__":
    for seed in range(3):
        print("seed", seed)
        for riga in genera_livello(seed):
            print(riga)
        print()