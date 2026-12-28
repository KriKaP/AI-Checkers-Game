<div align="center">

# AI Checkers Game

**A classic 8x8 Checkers desktop game built with Python & Pygame, featuring an autonomous Minimax AI opponent and a live 30-second turn timer.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2D%20GUI-00C853?style=for-the-badge&logo=python&logoColor=white)](https://www.pygame.org/)
[![AI](https://img.shields.io/badge/AI-Minimax%20(Depth%204)-FF6F00?style=for-the-badge)](#minimax-ai-architecture)
[![Repo](https://img.shields.io/badge/GitHub-AI--Checkers--Game-181717?style=for-the-badge&logo=github)](https://github.com/KriKaP/AI-Checkers-Game)

[Features](#features) | [Quick Start](#quick-start) | [How to Play](#how-to-play) | [AI Architecture](#minimax-ai-architecture) | [Project Structure](#project-structure) | [Customize](#customize-the-game)

</div>

---

## Features

| Feature | Details |
| :--- | :--- |
| **Minimax AI Opponent** | Plays as **White** using a depth-4 recursive Minimax search with alpha-beta pruning (`minimax/algorithm.py`) to evaluate future board states. |
| **30s Turn Timer** | Real-time countdown (`TURN_TIME_LIMIT = 30`) rendered on-screen; automatically switches turns if time expires. |
| **King Promotion & Multi-Jumps** | Reaching the opposite back row crowns a piece with `assets/crown.png`, unlocking bidirectional diagonal movement and chained captures. |
| **Visual Move Hints** | Selecting any valid piece highlights every legal destination square with a blue indicator dot. |
| **Warm Classic Board** | `800x800` px `8x8` board (`60 FPS`) with espresso (`(61, 43, 31)`) and bisque (`(255, 228, 196)`) squares. |

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/KriKaP/AI-Checkers-Game.git
cd AI-Checkers-Game
```

### 2. Install dependency

```bash
pip install -r requirements.txt
```

### 3. Launch the game

```bash
python main.py
```

### 4. Run unit tests

```bash
python -m unittest discover -s tests -v
```

---

## How to Play

1. **You play as Dark Brown (`RED` in code)** at the bottom of the board and make the opening move.
2. **Click a piece** to select it — all legal moves and jump destinations appear as **blue circles**.
3. **Click a blue circle** to move or capture opponent pieces (including multi-jump captures).
4. **Watch the clock** in the top-left corner (`Time: 30`). You have **30 seconds** per turn before the turn automatically passes.
5. **AI responds automatically** as **White** after evaluating board states with Minimax.
6. **Press `R` at any time** (including on the game-over banner) to restart the match.

<details>
<summary><strong>Interactive Rules & Mechanics Reference</strong> (click to expand)</summary>

<br>

- **Standard Pieces:** Move diagonally forward 1 square onto empty dark squares, or jump diagonally over an adjacent opponent piece to capture it.
- **Multi-Jump Captures:** When a capture lands adjacent to another capturable opponent piece, valid chained capture destinations are automatically calculated in `Board._traverse_left` / `Board._traverse_right`.
- **King Pieces:** Reaching row `0` (for player) or row `7` (for AI) promotes the piece via `piece.make_king()`, rendering `assets/crown.png` on top and allowing diagonal movement & captures both forward and backward.
- **Win Condition:** `Board.winner()` declares a winner when either side has `0` pieces remaining (`red_left <= 0` or `white_left <= 0`), and `Game.winner()` also detects when the active player has no legal moves left.

</details>

---

## Minimax AI Architecture

When it is White's turn, `main.py` invokes `minimax(game.get_board(), 4, WHITE, game)` to simulate legal move trees up to **4 plies deep** and choose the board state that maximizes White's advantage while assuming optimal play from the human player.

```mermaid
flowchart TD
    A["Game Loop (60 FPS)"] --> B{"Remaining Time <= 0?"}
    B -- Yes --> C["Switch Turn & Reset 30s Timer"]
    B -- No --> D{"Current Turn?"}
    D -- "Human (RED)" --> E["Mouse Click -> game.select(row, col)"]
    E --> F["Highlight Valid Moves / Execute Move & Captures"]
    D -- "AI (WHITE)" --> G["minimax(board, depth=4, max_player=True)"]
    G --> H["Generate All Legal & Multi-Jump Boards (deepcopy)"]
    H --> I{"Depth == 0 or Winner?"}
    I -- Yes --> J["Board.evaluate() Score"]
    I -- No --> K["Recurse Alternating Max (WHITE) / Min (RED)"]
    K --> G
    J --> L["game.ai_move(best_board)"]
    L --> C
    F --> A
```

<details>
<summary><strong>Explore the Heuristic & Search Details</strong> (click to expand)</summary>

<br>

### Evaluation Function (`Board.evaluate`)

At leaf nodes (`depth == 0` or terminal win state), the board is scored from White's perspective:

$$\text{score} = (\text{white\_left} - \text{red\_left}) + 0.5 \times (\text{white\_kings} - \text{red\_kings})$$

- **Piece Count Advantage:** `+1.0` per AI piece ahead of the player.
- **King Bonus:** `+0.5` extra weight for each king, incentivizing promotions and protecting crowned pieces.

### Move Simulation (`get_all_moves` & `simulate_move`)

- Iterates through every piece of the active color (`board.get_all_pieces(color)`).
- Computes `board.get_valid_moves(piece)` including capture chains.
- Clones the board via `copy.deepcopy(board)` and applies `simulate_move(...)` to produce candidate successor states for the Minimax tree.

</details>

---

## Project Structure

```text
AI-Checkers-Game/
├── main.py                  # Entry point, Pygame loop, 30s turn timer, input & AI trigger
├── __init__.py              # Package marker
├── assets/
│   └── crown.png            # Crown sprite (scaled to 45x25) for king pieces
├── checkers/
│   ├── __init__.py
│   ├── board.py             # 8x8 board state, move generation, captures, kinging, evaluation
│   ├── constants.py         # Dimensions (800x800), RGB palette, CROWN surface
│   ├── game.py              # Turn state, piece selection, move execution, valid move dots
│   └── piece.py             # Piece geometry, rendering, king crown overlay
└── minimax/
    ├── __init__.py
    └── algorithm.py         # Recursive Minimax search & board state simulation
```

<details>
<summary><strong>Module-by-Module Breakdown</strong> (click to expand)</summary>

<br>

| File | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| [`main.py`](main.py) | `main()`, `get_row_col_from_mouse()`, `TURN_TIME_LIMIT`, `FPS` | Runs the 60 FPS loop, tracks the 30s countdown, handles `MOUSEBUTTONDOWN`, and triggers AI moves. |
| [`checkers/constants.py`](checkers/constants.py) | `WIDTH`, `HEIGHT`, `ROWS`, `COLS`, `SQUARE_SIZE`, `CROWN` | Defines the `800x800` grid, colors (`RED`, `WHITE`, `BLACK`, `BLUE`, `GREY`), and loads `assets/crown.png`. |
| [`checkers/board.py`](checkers/board.py) | `Board`, `evaluate()`, `get_valid_moves()`, `move()`, `remove()`, `winner()` | Manages the `8x8` matrix, piece counts, king counts, diagonal traversal, and captures. |
| [`checkers/game.py`](checkers/game.py) | `Game`, `select()`, `_move()`, `draw_valid_moves()`, `change_turn()`, `ai_move()` | Coordinates active selection, valid move indicators, turn switching, and AI board updates. |
| [`checkers/piece.py`](checkers/piece.py) | `Piece`, `calc_pos()`, `make_king()`, `draw()` | Computes pixel centers and draws circular pieces with outlines and king crowns. |
| [`minimax/algorithm.py`](minimax/algorithm.py) | `minimax()`, `simulate_move()`, `get_all_moves()` | Explores future board states using `deepcopy` and selects the optimal AI move. |

</details>

---

## Customize the Game

Want to tweak AI difficulty, pace, or board aesthetics? Adjust these constants directly in the codebase:

<details>
<summary><strong>Configuration & Tuning Guide</strong> (click to expand)</summary>

<br>

| What to Change | File | Variable / Line | Default |
| :--- | :--- | :--- | :--- |
| **AI Lookahead Depth** | [`main.py`](main.py) | `minimax(game.get_board(), 4, WHITE, game)` | `4` *(lower = faster, higher = stronger)* |
| **Turn Timer (seconds)** | [`main.py`](main.py) | `TURN_TIME_LIMIT` | `30` |
| **Frame Rate** | [`main.py`](main.py) | `FPS` | `60` |
| **Window Size** | [`checkers/constants.py`](checkers/constants.py) | `WIDTH, HEIGHT` | `800, 800` |
| **Board & Piece Colors** | [`checkers/constants.py`](checkers/constants.py) | `RED`, `WHITE`, `BLACK`, `BLUE` | `(61, 43, 31)`, `(255, 255, 255)`, `(255, 228, 196)`, `(0, 0, 255)` |

</details>

<details>
<summary><strong>Troubleshooting</strong> (click to expand)</summary>

<br>

- **`FileNotFoundError: No file 'assets/crown.png'`**: Make sure your working directory is the project root (`AI-Checkers-Game/`) when running `python main.py`.
- **`ModuleNotFoundError: No module named 'pygame'`**: Install Pygame into your active Python environment with `pip install pygame`.

</details>
