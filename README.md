# SolvedChessBot

An experimental chess-engine project with a long-term research goal: investigate whether practical search, endgame databases, and proof-oriented methods can help establish the game-theoretic value of chess.

> **Research honesty:** chess has not been solved. This repository does not claim to know whether the initial position is a forced win for either side or a draw. A strong engine and a mathematically solved game are different achievements.

## Current milestone

The first version is a transparent Python engine featuring:

- Legal move generation and chess-rule handling through [ python-chess ](https://python-chess.readthedocs.io/).
- Iterative-deepening negamax search.
- Alpha-beta pruning.
- A transposition table with exact/lower/upper bounds.
- Capture and promotion ordering.
- Quiescence search to reduce the horizon effect.
- A simple material evaluation baseline.
- A command-line interface and initial tests.\n- A static browser interface in `index.html` with legal move highlighting, move history, undo, board flipping, status detection, and FEN display.

The search algorithm and evaluation are our code; python-chess currently acts as the trusted rules and move-generation layer. Replacing or independently verifying that layer is a later engineering/research milestone.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"
pytest
```

Analyze the initial position:

```bash
solvedchess --depth 5
```

Analyze a custom FEN with a time limit:

```bash
solvedchess --fen "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1" --depth 20 --time 2
```

## Roadmap

1. **Correctness:** broaden rule/perft tests, validate special moves, and add reproducible tactical test suites.
2. **Search strength:** principal-variation search, aspiration windows, killer/history heuristics, better transposition replacement, and benchmarking.
3. **Evaluation:** piece-square tables, mobility, king safety, pawn structure, and eventually a trained evaluator.
4. **Endgames:** integrate known tablebases for testing, then investigate building and verifying our own smaller tablebases.
5. **Proof-oriented research:** retrograde analysis, position-space reductions, and verifiable proofs for restricted position classes.
6. **Web interface:** `index.html` is the first static browser UI. It uses `chess.js` for browser-side legal move validation. GitHub Pages can host this frontend, but it does not run the Python search engine; connecting the AI will require a browser-compatible engine build (for example WebAssembly) or a separate backend service.

## Important distinction

A chess engine that is extremely difficult to beat is not necessarily a perfect engine. A *strong solution* would establish the game-theoretic result from the initial position and provide a strategy/proof that can be independently checked. That is far beyond the current implementation and may remain computationally infeasible.

## Development principles

- Correctness before playing strength.
- Every optimization must be backed by tests and benchmarks.
- Record search depth, nodes, time, and test positions so progress is measurable.
- Never describe an unproven evaluation as a mathematical proof.
