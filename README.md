# Chaser Runner Game

A 2D chase game built with Python and the [Arcade](https://api.arcade.academy/) library. Play as the runner and avoid the computer-controlled chaser while navigating around obstacles.

## Features

- The computer chaser uses A* pathfinding to navigate around obstacles.
- Survive for 60 seconds to win; getting caught gives the chaser the win.
- Toggle between single-player and two-player modes.
- The game scales its arena to a 1280 × 720 window.

## Requirements

- Python
- Arcade

Install Arcade with pip:

```bash
python -m pip install arcade
```

## Run

From the project directory, start the game with:

```bash
python chaserun.py
```

## Controls

| Key | Action |
| --- | --- |
| Arrow keys | Move the runner |
| Tab | Toggle between the computer chaser and two-player modes |
| WASD | Move player 2 in two-player mode |
| Esc | Restart the game |

In two-player mode, the arrow keys control player 1 and WASD controls player 2. In single-player mode, WASD movement is replaced by the computer chaser.
