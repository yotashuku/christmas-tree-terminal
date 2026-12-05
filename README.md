# christmas-tree-terminal
A colorful animated Christmas tree in the terminal, featuring 3D rotation, glowing lights, snowfall, aurora, shooting stars, and fireworks. Built with Python using only the standard library.
# Christmas Tree Terminal Animation

A colorful animated Christmas tree rendered directly in the terminal using Python.

This project features a rotating 3D ASCII Christmas tree surrounded by animated lights, falling snow, aurora, shooting stars, and colorful fireworks.

## Features

- **3D Rotating Christmas Tree** – Dynamically rendered tree with layered foliage.
- **Animated Christmas Lights** – Colorful ornaments and glowing LED decorations.
- **Falling Snow** – Three layers of animated snowflakes.
- **Northern Lights** – Animated aurora ribbons across the night sky.
- **Shooting Stars** – Occasional shooting stars with glowing trails.
- **Fireworks** – Multiple explosion patterns with colorful particle effects.
- **Festive Decorations** – A glowing golden star, Christmas presents, and a snowy ground.
- **Terminal Rendering** – Full-screen animation using ANSI escape sequences and 24-bit True Color.

## Requirements

- Python 3.8 or later.
- A terminal that supports ANSI escape sequences.
- 24-bit True Color support recommended.
- Unicode character support recommended.

No third-party packages are required. This project uses only the Python standard library.

## Installation

Clone the repository:

```bash
git clone https://github.com/yeran705/christmas-tree-terminal.git
```

Navigate to the project directory:

```bash
cd christmas-tree-terminal
```

## Usage

Run the animation:

```bash
python3 christmas_tree.py
```

The animation will start automatically and continue running in the terminal.

Press `Ctrl + C` to stop the animation and restore the terminal display.

## Terminal Configuration

For the best visual experience:

- Use a sufficiently large terminal window.
- Enable 24-bit True Color support.
- Ensure Unicode characters are supported.
- Resize the terminal window if the Christmas tree does not fit properly.

## Project Structure

```text
christmas-tree-terminal/
├── christmas_tree.py
└── README.md
```

## Technical Details

The animation is built with Python and uses several standard library modules:

- `math` – Mathematical calculations and 3D rotation.
- `random` – Randomized visual effects and particle generation.
- `shutil` – Terminal size detection.
- `sys` – Terminal output and ANSI control sequences.
- `time` – Animation timing and frame updates.

The rendering system uses depth-based character placement, RGB color sequences, and frame-by-frame terminal updates.

## License

No license has been specified for this project.
