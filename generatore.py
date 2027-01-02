import json
import os
import random
from collections import deque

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


def e_risolvibile(mappa, evita_trappole=True):
    altezza = len(mappa)
    larghezza = len(mappa[0])
    partenze = []
    uscite = []

    for y in range(altezza):
        for x in range(larghezza):
            if mappa[y][x] == "S":
                partenze.append((x, y))
            elif mappa[y][x] == "E":
                uscite.append((x, y))

    if len(partenze) != 1 or len(uscite) != 1:
        return False

    ammesse = {"#", "S", "E"} if evita_trappole else {"#", "S", "T", "E"}
    inizio = partenze[0]
    obiettivo = uscite[0]
    coda = deque([inizio])
    visitati = {inizio}

    while coda:
        x, y = coda.popleft()
        if (x, y) == obiettivo:
            return True
        for vx, vy in caselle_vicine(x, y, larghezza, altezza):
            if (vx, vy) not in visitati and mappa[vy][vx] in ammesse:
                visitati.add((vx, vy))
                coda.append((vx, vy))
    return False


def genera_livello(
    seed,
    prob_trappola=0.25,
    prob_muro_interno=0.10,
    prob_muro_bordo=0.25,
):
    rng = random.Random(seed)
    larghezza = rng.randint(LATO_MIN, LATO_MAX)
    altezza = rng.randint(LATO_MIN, LATO_MAX)
    lunghezza = rng.randint(max(larghezza, altezza), larghezza + altezza)
    percorso = crea_percorso(rng, larghezza, altezza, lunghezza)
    percorso_set = set(percorso)

    # 1. Scava il percorso sicuro e gli slarghi casuali
    griglia = [["."] * larghezza for _ in range(altezza)]
    for x, y in percorso:
        griglia[y][x] = "#"
        if rng.random() < 0.3:
            for vx, vy in caselle_vicine(x, y, larghezza, altezza):
                griglia[vy][vx] = "#"

    # 2. Piazza trappole (T) e qualche muro interno (W) solo fuori dal percorso sicuro
    for y in range(altezza):
        for x in range(larghezza):
            if griglia[y][x] == "#" and (x, y) not in percorso_set:
                r = rng.random()
                if r < prob_trappola:
                    griglia[y][x] = "T"
                elif r < prob_trappola + prob_muro_interno:
                    griglia[y][x] = "W"

    # 3. Piazza partenza (S) e uscita (E) alle estremità del percorso sicuro
    sx, sy = percorso[0]
    griglia[sy][sx] = "S"
    ex, ey = percorso[-1]
    griglia[ey][ex] = "E"

    # 4. Piazza muri (W) sulle caselle vuote adiacenti a pavimento/S/T/E (sponde)
    candidate_muri = []
    for y in range(altezza):
        for x in range(larghezza):
            if griglia[y][x] == ".":
                vicine = caselle_vicine(x, y, larghezza, altezza)
                if any(griglia[vy][vx] in ("#", "S", "T", "E") for vx, vy in vicine):
                    candidate_muri.append((x, y))

    for x, y in candidate_muri:
        if rng.random() < prob_muro_bordo:
            griglia[y][x] = "W"

    return ["".join(riga) for riga in griglia]


def salva_dataset(
    percorso_file,
    n_livelli,
    seed_iniziale=0,
    prefisso="livello",
    evita_duplicati=None,
    massa_min=1.0,
    massa_max=1.0,
):
    if evita_duplicati is None:
        evita_duplicati = set()

    livelli = []
    seed = seed_iniziale

    while len(livelli) < n_livelli:
        mappa = genera_livello(seed)
        chiave = tuple(mappa)

        if chiave not in evita_duplicati and e_risolvibile(mappa, evita_trappole=True):
            evita_duplicati.add(chiave)
            rng_massa = random.Random(seed + 1_000_000)
            massa_iniziale = round(rng_massa.uniform(massa_min, massa_max), 2)

            livelli.append({
                "id": f"{prefisso}_{len(livelli):04d}",
                "seed": seed,
                "larghezza": len(mappa[0]),
                "altezza": len(mappa),
                "num_muri": sum(riga.count("W") for riga in mappa),
                "num_trappole": sum(riga.count("T") for riga in mappa),
                "massa_iniziale": massa_iniziale,
                "mappa": mappa,
            })

        seed += 1

    cartella = os.path.dirname(percorso_file)
    if cartella:
        os.makedirs(cartella, exist_ok=True)

    with open(percorso_file, "w", encoding="utf-8") as file:
        json.dump(livelli, file, indent=2)

    print(f"Salvati {len(livelli)} livelli in {percorso_file}")
    return livelli


if __name__ == "__main__":
    mappe_usate = set()
    salva_dataset("dataset/levels_train.json", 200, seed_iniziale=0, prefisso="train", evita_duplicati=mappe_usate)
    salva_dataset("dataset/levels_val.json", 30, seed_iniziale=10_000, prefisso="val", evita_duplicati=mappe_usate)
    salva_dataset("dataset/levels_eval.json", 50, seed_iniziale=20_000, prefisso="eval", evita_duplicati=mappe_usate)