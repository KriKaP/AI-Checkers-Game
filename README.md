<div align="center">

# AI Checkers Game

**A classic 8x8 Checkers desktop game built with Python & Pygame, featuring a Minimax AI opponent with alpha-beta pruning, full multi-jump and mandatory capture rules, and a live 30-second turn timer.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2D%20GUI-00C853?style=for-the-badge&logo=python&logoColor=white)](https://www.pygame.org/)
[![AI](https://img.shields.io/badge/AI-Minimax%20%2B%20Alpha--Beta-FF6F00?style=for-the-badge)](#minimax-ai-architecture)
[![Repo](https://img.shields.io/badge/GitHub-AI--Checkers--Game-181717?style=for-the-badge&logo=github)](https://github.com/KriKaP/AI-Checkers-Game)

[Features](#features) | [Quick Start](#quick-start) | [How to Play](#how-to-play) | [AI Architecture](#minimax-ai-architecture) | [Project Structure](#project-structure) | [Customize](#customize-the-game)

</div>

---

## Features

| Feature | Details |
| :--- | :--- |
| **Minimax + Alpha-Beta AI** | Plays as **White** using depth-4 Minimax with alpha-beta pruning, capture-first move ordering, and positional tie-breaking (`minimax/algorithm.py`). |
| **30s Turn Timer** | Real-time countdown (`TURN_TIME_LIMIT = 30`) rendered in a compact top-left badge; resets only after a legal move and passes the turn when time expires. |
| **King Promotion & Multi-Jumps** | Reaching the opposite back row crowns a piece with `assets/crown.png` (ending the turn per English Draughts rules). Kings can chain jumps in all four directions, including loop captures back to the origin square. |
| **Mandatory Captures & Hints** | Enforces mandatory captures with gold ring highlights, blue destination dots, and clear status alerts. |
| **Win, Stalemate & Draw Detection** | Detects zero-piece wins, blocked/no-legal-move stalemates, 40-move draws, and threefold repetition, with an end-of-game overlay (`R` to restart, `Esc` to quit). |
| **Warm Classic Board** | `800x800` px `8x8` board (`60 FPS`) with warm oak (`(165, 118, 78)`) dark squares, bisque (`(255, 228, 196)`) light squares, and high-contrast piece outlines. |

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
2. **Click a piece** to select it — a **gold ring** highlights your selection and legal destinations appear as **blue circles**.
3. **Mandatory captures:** When any of your pieces can capture, those pieces are highlighted in gold and you must jump.
4. **Click a blue circle** to move or execute a full multi-jump capture chain.
5. **Watch the clock** in the top-left corner (`30s | You`). You have **30 seconds** per turn before the turn automatically passes.
6. **AI responds automatically** as **White** using Minimax with alpha-beta pruning.
7. **Press `R`** anytime to restart, or **`Esc`** to quit.

<details>
<summary><strong>Interactive Rules & Mechanics Reference</strong> (click to expand)</summary>

<br>

- **Standard Pieces:** Move diagonally forward 1 square onto empty dark squares, or jump diagonally over an adjacent opponent piece to capture it.
- **Multi-Jump Captures:** Full chained capture sequences are computed via DFS in `Board._get_jump_moves`. Players must complete the entire jump chain and cannot jump the same enemy piece twice.
- **Mandatory Captures:** If any piece of the active player has a legal jump, only jump moves are allowed that turn.
- **King Pieces:** Reaching row `0` (for player) or row `7` (for AI) promotes the piece once via `piece.make_king()` and ends a non-king's jump turn immediately. Kings move and capture diagonally in all four directions (including changing direction mid-chain and looping back to the starting square).
- **Win & Draw Conditions:** `Board.winner(turn)` declares a winner when either side has `0` pieces remaining or zero legal moves. `Game.is_draw()` detects draws via the 40-move (80-halfmove) no-capture/non-king clock and threefold repetition.

</details>

---

## Minimax AI Architecture

When it is White's turn, `main.py` invokes `minimax(game.get_board(), AI_DEPTH, True, game)` to simulate legal move trees up to **4 plies deep** with alpha-beta pruning and choose the board state that maximizes White's advantage while assuming optimal play from the human player.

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

At leaf nodes (`depth == 0`), the board is scored from White's perspective:

$$\text{score} = (\text{white\_left} - \text{red\_left}) + 0.5 \times (\text{white\_kings} - \text{red\_kings}) + \text{positional\_bonus}$$

- **Piece Count Advantage:** `+1.0` per AI piece ahead of the player.
- **King Bonus:** `+0.5` extra weight for each king, incentivizing promotions and protecting crowned pieces.
- **Positional Tie-Breaker:** Small advancement (`0.04` per row for non-kings) and center-control (`0.02` per column toward center) bonus so the AI plays purposefully without sacrificing material.
- **Terminal Scores:** Winning states return `+/-(10000 + depth)` so the AI prefers faster wins and delays losses.

### Move Simulation (`get_all_moves` & `simulate_move`)

- Respects mandatory captures (`board.has_captures(color)`) and orders capture moves first to maximize alpha-beta pruning.
- Clones the board via `copy.deepcopy(board)` and resolves skipped pieces on the cloned board before calling `simulate_move(...)`.

</details>

---

## Project Structure

```text
AI-Checkers-Game/
├── .github/workflows/ci.yml # GitHub Actions CI (syntax check & unit tests)
├── main.py                  # Entry point, Pygame loop, 30s turn timer, input & AI trigger
├── requirements.txt         # Python dependency (pygame>=2.5.0)
├── __init__.py              # Package marker
├── assets/
│   └── crown.png            # Crown sprite (scaled to 45x25) for king pieces
├── checkers/
│   ├── __init__.py
│   ├── board.py             # 8x8 board state, DFS multi-jumps, kinging, evaluation
│   ├── constants.py         # Dimensions (800x800), RGB palette, CROWN surface
│   ├── game.py              # Turn state, mandatory captures, draws, valid move hints
│   └── piece.py             # Piece geometry, rendering, king crown overlay
├── minimax/
│   ├── __init__.py
│   └── algorithm.py         # Alpha-beta Minimax search & board state simulation
└── tests/
    └── test_checkers.py     # Unit test suite for board, game, and minimax logic
```

<details>
<summary><strong>Module-by-Module Breakdown</strong> (click to expand)</summary>

<br>

| File | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| [`main.py`](main.py) | `main()`, `get_row_col_from_mouse()`, `TURN_TIME_LIMIT`, `AI_DEPTH`, `FPS` | Runs the 60 FPS loop, tracks the 30s countdown, handles input/restart, and triggers AI moves. |
| [`checkers/constants.py`](checkers/constants.py) | `WIDTH`, `HEIGHT`, `ROWS`, `COLS`, `SQUARE_SIZE`, `CROWN` | Defines the `800x800` grid, colors, and loads `assets/crown.png` relative to package root. |
| [`checkers/board.py`](checkers/board.py) | `Board`, `evaluate()`, `get_valid_moves()`, `get_legal_moves()`, `move()`, `remove()`, `winner()` | Manages the `8x8` matrix, piece/king counts, DFS multi-jumps, and board evaluation. |
| [`checkers/game.py`](checkers/game.py) | `Game`, `select()`, `_move()`, `is_draw()`, `change_turn()`, `ai_move()` | Coordinates active selection, mandatory captures, draw detection, and AI board updates. |
| [`checkers/piece.py`](checkers/piece.py) | `Piece`, `calc_pos()`, `make_king()`, `draw()` | Computes pixel centers and draws circular pieces with contrasting outlines and king crowns. |
| [`minimax/algorithm.py`](minimax/algorithm.py) | `minimax()`, `simulate_move()`, `get_all_moves()` | Explores future board states using alpha-beta pruning and capture-first move ordering. |
| [`tests/test_checkers.py`](tests/test_checkers.py) | `TestBoard`, `TestMinimaxAndGame` | Verifies board parity, multi-jumps, kinging, mandatory captures, draws, and AI correctness. |

</details>

---

## Customize the Game

Want to tweak AI difficulty, pace, or board aesthetics? Adjust these constants directly in the codebase:

<details>
<summary><strong>Configuration & Tuning Guide</strong> (click to expand)</summary>

<br>

| What to Change | File | Variable / Line | Default |
| :--- | :--- | :--- | :--- |
| **AI Lookahead Depth** | [`main.py`](main.py) | `AI_DEPTH` | `4` *(lower = faster, higher = stronger)* |
| **Turn Timer (seconds)** | [`main.py`](main.py) | `TURN_TIME_LIMIT` | `30` |
| **Frame Rate** | [`main.py`](main.py) | `FPS` | `60` |
| **Window Size** | [`checkers/constants.py`](checkers/constants.py) | `WIDTH, HEIGHT` | `800, 800` |
| **Board & Piece Colors** | [`checkers/constants.py`](checkers/constants.py) | `RED`, `WHITE`, `DARK_SQUARE`, `LIGHT_SQUARE`, `BLUE` | `(61, 43, 31)`, `(255, 255, 255)`, `(165, 118, 78)`, `(255, 228, 196)`, `(30, 120, 220)` |

</details>

<details>
<summary><strong>Troubleshooting</strong> (click to expand)</summary>

<br>

- **`ModuleNotFoundError: No module named 'pygame'`**: Install Pygame into your active Python environment with `pip install -r requirements.txt`.
- **Asset path resolution:** `assets/crown.png` is resolved relative to `checkers/constants.py`, so you can launch `python main.py` from any working directory.

</details>
