# Agentic 2048 Environment

A seeded, deterministic 2048 game environment implemented as a local Python HTTP server. Specifically designed for use as a benchmark for AI coding and agentic models.

## Installation & Running

### Prerequisites
- Python 3.x (no external dependencies required)

### Start the Server
```bash
python server.py
```
The server starts on `http://localhost:8000`.

### Play Manually
Open `index.html` in any modern web browser to play using a graphical interface.

### Run Tests
```bash
python -m unittest discover tests
```

## API Endpoints

### `POST /game/new`
Starts a new game with a specified seed.
- **Request Body**: `{"seed": 12345}`
- **Response**: Complete game state.

### `GET /game/state`
Retrieves the current game state.
- **Response**: `{"seed": 12345, "board": [[...], ...], "score": 0, ...}`

### `POST /game/move`
Submits a move.
- **Request Body**: `{"direction": "up"}` (Valid: `up`, `down`, `left`, `right`)
- **Response**: The resulting authoritative game state.

### `GET /game/history`
Returns the move history for the current session.

## Determinism & Reproducibility

The environment is strictly deterministic. Using the same seed in `POST /game/new` will always produce the same sequence of tiles and board states for a given sequence of moves.

### Guarantee
- Seeded RNG: Each game instance uses its own `random.Random(seed)` instance.
- State Authority: The server is the sole source of truth.
- Reproducibility: Any game can be perfectly recreated by providing the seed and the list of moves.

## AI Agent Interaction

An AI agent should interact with the environment by treating the API as a tool.

### Example Workflow
1. Call `POST /game/new` with a seed.
2. Call `GET /game/state` to inspect the current 4x4 board.
3. Call `POST /game/move` with a chosen direction.
4. Parse the response to see the new board state.
5. Repeat until `game_over` is `true` or `won` is `true`.

### Tool Definition Suggestion
If defining this as a tool for an LLM, provide the following descriptions:
- `start_game(seed)`: Initializes a new game.
- `get_state()`: Returns the current board and score.
- `make_move(direction)`: Executes a move and returns the new state.
