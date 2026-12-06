from scoring import closing, deal_points, score


def deal(declarer, level, suit, tricks, doubled=0):
    return {"declarer": declarer, "level": level, "suit": suit, "tricks": tricks, "doubled": doubled}


def points(level, suit, tricks, doubled=0, vul=False):
    return deal_points(deal("N", level, suit, tricks, doubled), vul)


def test_made_contracts():
    assert points(3, "NT", 9) == (100, 0, 0)
    assert points(4, "S", 11) == (120, 30, 0)
    assert points(2, "C", 10) == (40, 40, 0)
    assert points(2, "H", 9, doubled=1, vul=True) == (120, 250, 0)
    assert points(1, "NT", 9, doubled=2) == (160, 500, 0)


def test_slams():
    assert points(6, "NT", 12, vul=True) == (190, 750, 0)
    assert points(6, "H", 13) == (180, 530, 0)
    assert points(7, "C", 13, doubled=2) == (560, 1100, 0)
    assert points(7, "S", 13, vul=True) == (210, 1500, 0)


def test_undertricks():
    assert points(4, "S", 8) == (0, 0, 100)
    assert points(4, "S", 8, vul=True) == (0, 0, 200)
    assert [points(7, "NT", 13 - n, doubled=1)[2] for n in range(1, 6)] == [100, 300, 500, 800, 1100]
    assert [points(7, "NT", 13 - n, doubled=1, vul=True)[2] for n in range(1, 5)] == [200, 500, 800, 1100]
    assert points(3, "D", 8, doubled=2) == (0, 0, 200)
    assert points(3, "D", 7, doubled=2, vul=True) == (0, 0, 1000)


def test_closing_contracts():
    assert closing(0) == {"C": 5, "D": 5, "H": 4, "S": 4, "NT": 3}
    assert closing(40) == {"C": 3, "D": 3, "H": 2, "S": 2, "NT": 2}
    assert closing(60) == {"C": 2, "D": 2, "H": 2, "S": 2, "NT": 1}
    assert closing(90) == {"C": 1, "D": 1, "H": 1, "S": 1, "NT": 1}


def test_rubber_two_nil():
    s = score([deal("N", 3, "NT", 9), deal("S", 4, "H", 10)])
    assert s["rubbers"][0]["done"]
    assert s["rubbers"][0]["total"] == [920, 0]
    assert s["rubbers"][0]["above"][-1] == {"deal": None, "side": 0, "pts": 700, "label": "rober"}
    assert s["vul"] == [False, False]
    assert [d["closed"] for d in s["deals"]] == ["partia", "rober"]


def test_rubber_two_one_and_next_rubber():
    s = score([deal("N", 3, "NT", 9), deal("E", 4, "S", 10), deal("W", 5, "C", 11), deal("N", 1, "C", 7)])
    assert s["rubbers"][0]["total"] == [100, 120 + 100 + 500]
    assert len(s["rubbers"]) == 2
    assert s["part"] == [20, 0]
    assert s["total"] == [120, 720]


def test_vulnerability_and_partscore_reset():
    s = score([deal("N", 2, "H", 8), deal("E", 3, "NT", 9)])
    assert s["vul"] == [False, True]
    assert s["part"] == [0, 0]
    assert s["closing"][0] == closing(0)
    s = score([deal("N", 2, "H", 8), deal("E", 3, "NT", 9), deal("E", 4, "S", 9)])
    assert s["deals"][-1] == {"pts": [100, 0], "closed": None}


def test_partscores_add_up_to_game():
    s = score([deal("N", 2, "H", 8), deal("S", 2, "C", 8)])
    assert s["vul"] == [True, False]
    assert len(s["rubbers"][0]["games"]) == 2


def test_unfinished_rubber():
    deals = [deal("N", 3, "NT", 9), deal("E", 1, "NT", 7)]
    assert score(deals)["total"] == [100, 40]
    s = score(deals, finished=True)
    assert s["total"] == [400, 140]
    assert [a["label"] for a in s["rubbers"][0]["above"]] == ["partia", "zapis częściowy"]


def test_finished_after_complete_rubber_adds_nothing():
    deals = [deal("N", 3, "NT", 9), deal("S", 4, "H", 10)]
    assert score(deals, finished=True)["total"] == [920, 0]


def test_points_round_to_hundreds_per_rubber():
    s = score([deal("N", 3, "NT", 9), deal("E", 4, "S", 11), deal("W", 5, "C", 11), deal("N", 2, "S", 9)])
    assert s["rubbers"][0]["total"] == [100, 750]
    assert s["rubbers"][0]["points"] == [1, 8]
    assert s["rubbers"][1]["total"] == [90, 0]
    assert s["rubbers"][1]["points"] == [1, 0]
    assert s["points"] == [2, 8]


def test_empty():
    s = score([])
    assert s["rubbers"] == [] and s["total"] == [0, 0] and s["vul"] == [False, False]
