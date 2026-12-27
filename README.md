# Zapis robrowy

> **Archiwum.** Od 8.12.2026 zapis robrowy jest częścią kursu w repozytorium
> [`JurekChleb/brydz`](https://github.com/JurekChleb/brydz) (`api/rubber.py`, `www/zapis.html`,
> logowanie przez Cloudflare Access zamiast PIN-u) i tam jest rozwijany. To repozytorium
> zostaje jako wersja samodzielna; na Raspberry Pi nie jest wdrożone (stan 27.12.2026).

Punktacja brydża robrowego dla jednego stołu: spotkanie (nazwa, data, gracze), rozdania
(rozgrywający, kontrakt, wynik), automatyczny zapis nad i pod kreską, znaczniki przed partią
(zielony) / po partii (czerwony) i kontrakty brakujące do partii.

- `scoring.py` – punktacja (czysta funkcja: lista rozdań → zapis), testy w `test_scoring.py`
- `app.py` – API (FastAPI) i baza SQLite w `data/bridge.db`
- `static/index.html` – cały frontend

Zasady: międzynarodowy zapis robrowy, bez honorów. Rober 700 (2:0) lub 500 (2:1).
„Zakończ całkowicie” przy niedokończonym robrze dolicza 300 za partię i 100 za zapis częściowy
(gdy ma je tylko jedna strona) i blokuje dalsze zmiany.

Punkty robrowe: zapis każdej pary w robrze zaokrąglony do setek (50 w górę), np. 1230 : 890 → 12 : 9.
Tabela zbiorcza (przycisk z wynikiem w nagłówku) pokazuje punkty każdego robra i sumę spotkania.

Podgląd jest otwarty, zapisywanie wymaga PIN-u (`BRIDGE_PIN`).

## Uruchomienie na Raspberry Pi

```sh
git clone https://github.com/JurekChleb/Bridge-rubber-scoring.git && cd Bridge-rubber-scoring
cp .env.example .env    # ustaw własny BRIDGE_PIN
docker compose up -d --build
```

Aplikacja słucha na `127.0.0.1:8321`.

## Domena (Cloudflare Tunnel)

`brydz-chlebowski.uk` należy do kursu z repozytorium `brydz`; zapis robrowy jest tam stroną
`zapis.html`. Wersja samodzielna nie jest pod tą domeną dostępna.

Żeby wystawić wersję samodzielną, w Cloudflare Zero Trust → Networks → Tunnels dodaj do tunelu
na RPi „Public hostname” z inną nazwą hosta → `http://localhost:8321`. Jeśli `cloudflared`
działa w Dockerze, a nie na hoście, zamiast `localhost` potrzebna jest wspólna sieć Dockera
i adres `http://bridge:8000`.

## Testy i praca lokalna

```sh
pip install -r requirements.txt pytest
pytest
BRIDGE_PIN=1234 uvicorn app:app --reload
```

## Kopia zapasowa

Wystarczy skopiować plik `data/bridge.db`.
