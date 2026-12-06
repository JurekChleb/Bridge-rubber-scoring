TRICK = {"C": 20, "D": 20, "H": 30, "S": 30, "NT": 30}
SIDE = {"N": 0, "S": 0, "E": 1, "W": 1}


def contract_value(suit, level):
    return TRICK[suit] * level + (10 if suit == "NT" else 0)


def deal_points(d, vul):
    """Zwraca (pod kreską, premie rozgrywających, kara dla obrońców)."""
    diff = d["tricks"] - d["level"] - 6
    dbl = d["doubled"]
    if diff < 0:
        n = -diff
        if not dbl:
            return 0, 0, n * (100 if vul else 50)
        pen = 200 + 300 * (n - 1) if vul else 100 + 200 * min(n - 1, 2) + 300 * max(n - 3, 0)
        return 0, 0, pen * dbl
    below = contract_value(d["suit"], d["level"]) * 2**dbl
    overtrick = 100 * dbl * (2 if vul else 1) if dbl else TRICK[d["suit"]]
    above = diff * overtrick + 50 * dbl
    if d["level"] == 6:
        above += 750 if vul else 500
    if d["level"] == 7:
        above += 1500 if vul else 1000
    return below, above, 0


def closing(part):
    return {s: next(l for l in range(1, 8) if contract_value(s, l) >= 100 - part) for s in TRICK}


def score(deals, finished=False):
    rubbers, summary = [], []
    r, games, part = None, [0, 0], [0, 0]

    def above(side, pts, deal, label=""):
        r["above"].append({"deal": deal, "side": side, "pts": pts, "label": label})
        r["total"][side] += pts

    for no, d in enumerate(deals, 1):
        if r is None or r["done"]:
            r, games, part = {"games": [[]], "above": [], "total": [0, 0], "done": False}, [0, 0], [0, 0]
            rubbers.append(r)
        side = SIDE[d["declarer"]]
        below, bonus, penalty = deal_points(d, games[side] > 0)
        pts = [0, 0]
        pts[side] = below + bonus
        pts[1 - side] = penalty
        closed = None
        if penalty:
            above(1 - side, penalty, no)
        if bonus:
            above(side, bonus, no)
        if below:
            r["games"][-1].append({"deal": no, "side": side, "pts": below})
            r["total"][side] += below
            part[side] += below
            if part[side] >= 100:
                games[side] += 1
                part = [0, 0]
                if games[side] == 2:
                    above(side, 500 if games[1 - side] else 700, None, "rober")
                    r["done"] = True
                    closed = "rober"
                else:
                    r["games"].append([])
                    closed = "partia"
        summary.append({"pts": pts, "closed": closed})

    if r is None or r["done"]:
        games, part = [0, 0], [0, 0]
    elif finished:
        if sorted(games) == [0, 1]:
            above(games.index(1), 300, None, "partia")
        if sorted(part)[0] == 0 and sorted(part)[1] > 0:
            above(part.index(max(part)), 100, None, "zapis częściowy")

    for x in rubbers:
        x["points"] = [(t + 50) // 100 for t in x["total"]]

    return {
        "rubbers": rubbers,
        "deals": summary,
        "vul": [g > 0 for g in games],
        "part": part,
        "closing": [closing(p) for p in part],
        "total": [sum(x["total"][s] for x in rubbers) for s in (0, 1)],
        "points": [sum(x["points"][s] for x in rubbers) for s in (0, 1)],
    }
