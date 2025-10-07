# Funhouse Casino

This project contains a small slot machine game named **Funhouse Casino**.
It comprises three main components:

* **`game.py`** – Core game logic and a graphical front‑end built
  with pygame. You can run this file to play the slot machine locally.
  Press the space bar or click the mouse to spin the reels. If all
  three reels land on the same symbol you win; otherwise you lose.
  Sounds and a themed background are included. There is no betting
  mechanism or monetary reward – it is purely for entertainment.

* **`database.py`** – A simple SQLite wrapper for recording spin
  outcomes and retrieving aggregate statistics. It can create the
  database automatically and stores wins and losses in a `results`
  table.

* **`server.py`** – A minimal HTTP server that exposes two endpoints:
  `POST /spin` performs a spin, records the outcome in the database
  and returns the symbols and result as JSON; `GET /stats` returns
  cumulative win/lose counts. The server uses Python’s built‑in
  `http.server` module and requires no external dependencies. It is
  intended for demonstration and should not be exposed to untrusted
  networks.

## Installation

1. Ensure you have Python 3.10+ installed.
2. Install pygame if you intend to use the graphical front‑end:

   ```sh
   pip install pygame
   ```

   (If you only plan to use the API server, pygame is not required.)

## Running the Game

From the root of this directory, run:

```sh
python game.py
```

This will open a window showing three slot reels. Press **SPACE** or
click the mouse to spin. After the reels stop you will see a message
indicating whether you have won. The background and sound effects are
loaded from the `assets` folder.

## Running the API Server

The API server provides endpoints to perform spins programmatically and
to query statistics. To start the server:

```sh
python server.py --port 8000
```

By default the server listens on all interfaces (0.0.0.0). Two
endpoints are available:

* `POST /spin` – Returns a JSON object like

  ```json
  {
    "symbols": ["CHERRY", "LEMON", "DIAMOND"],
    "result": "lose"
  }
  ```

* `GET /stats` – Returns cumulative counts of wins and losses, for
  example:

  ```json
  {
    "win": 3,
    "lose": 7
  }
  ```

The results are stored in `game.db` in the same directory. The
database will be created automatically on first use.

## Notes

* Sound playback may fail on systems without an available audio device.
  In such cases the game will run silently and the API server will
  continue to function.
* The HTTP server is rudimentary and intended for local or development
  use only. It lacks security features and should not be used in
  production environments.