# Tic-Tac-Toe — Clean & Correct

A minimal, **correct** Tic-Tac-Toe built on first principles:
- Valid moves only
- X always starts
- Alternating turns
- Instant win/draw detection
- Human vs Human and Human vs AI (perfect-play AI)

## Run

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `game.py` — pure rules and board utilities
- `ai.py` — optimal AI (minimax + alpha-beta)
- `app.py` — Streamlit UI
- `requirements.txt` — dependencies
