import time
import streamlit as st
from game import new_board, current_player, is_legal, play, winner, is_draw, pretty_cell, winning_line, X, O, EMPTY
from ai import best_move

st.set_page_config(page_title="Tic-Tac-Toe — Clean", page_icon="🎯", layout="centered")

# ----------- Session State -----------
if "board" not in st.session_state:
    st.session_state.board = new_board()
if "mode" not in st.session_state:
    st.session_state.mode = "Human vs AI"  # "Human vs Human" | "AI vs AI (Auto-play)"
if "human_symbol" not in st.session_state:
    st.session_state.human_symbol = X
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "algo_ai" not in st.session_state:
    st.session_state.algo_ai = "Alpha-Beta"  # for Human vs AI
if "algo_x" not in st.session_state:
    st.session_state.algo_x = "Alpha-Beta"   # for AI vs AI
if "algo_o" not in st.session_state:
    st.session_state.algo_o = "Minimax"
if "auto_play" not in st.session_state:
    st.session_state.auto_play = False
if "auto_delay" not in st.session_state:
    st.session_state.auto_delay = 0.5  # seconds between moves
if "last_stats" not in st.session_state:
    st.session_state.last_stats = None  # keeps last AI move stats

# ----------- Sidebar Controls -----------
st.sidebar.header("Game Settings")
mode = st.sidebar.radio("Mode", ["Human vs AI", "Human vs Human", "AI vs AI (Auto-play)"])
if mode != st.session_state.mode:
    st.session_state.mode = mode
    st.session_state.board = new_board()
    st.session_state.game_over = False
    st.session_state.auto_play = False
    st.session_state.last_stats = None

if st.session_state.mode == "Human vs AI":
    human_symbol = st.sidebar.radio("You play as", [X, O], index=0, horizontal=True)
    if human_symbol != st.session_state.human_symbol:
        st.session_state.human_symbol = human_symbol
        st.session_state.board = new_board()
        st.session_state.game_over = False

    algo_ai = st.sidebar.radio("AI algorithm", ["Minimax", "Alpha-Beta"], index=1)
    st.session_state.algo_ai = algo_ai

elif st.session_state.mode == "AI vs AI (Auto-play)":
    st.sidebar.subheader("AI Algorithms")
    st.session_state.algo_x = st.sidebar.radio("AI for X", ["Minimax", "Alpha-Beta"], index=1, key="algo_x_radio")
    st.session_state.algo_o = st.sidebar.radio("AI for O", ["Minimax", "Alpha-Beta"], index=0, key="algo_o_radio")
    st.session_state.auto_delay = st.sidebar.slider("Move delay (seconds)", 0.0, 1.5, st.session_state.auto_delay, 0.1)
    cols = st.sidebar.columns(3)
    with cols[0]:
        if st.button("▶️ Play"):
            st.session_state.auto_play = True
    with cols[1]:
        if st.button("⏸ Pause"):
            st.session_state.auto_play = False
    with cols[2]:
        if st.button("🔄 Restart"):
            st.session_state.board = new_board()
            st.session_state.game_over = False
            st.session_state.last_stats = None

else:
    if st.sidebar.button("🔄 Restart"):
        st.session_state.board = new_board()
        st.session_state.game_over = False
        st.session_state.last_stats = None

# ----------- Status -----------
turn = current_player(st.session_state.board)
w = winner(st.session_state.board)
if w:
    st.session_state.game_over = True
    st.success(f"Game over — **{w}** wins!")
elif is_draw(st.session_state.board):
    st.session_state.game_over = True
    st.info("Game over — **Draw**.")
else:
    st.caption(f"Turn: **{turn}**")

# Show last AI performance metrics
if st.session_state.last_stats is not None:
    stats = st.session_state.last_stats
    with st.expander("Performance", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Algorithm", stats['algo'])
        c2.metric("Decision time", f"{stats['elapsed_ms']:.1f} ms")
        c3.metric("Nodes explored", f"{stats['nodes']}")
        c4.metric("Pruning eff.", f"{stats['pruning_efficiency']:.1f}%")

# ----------- Board UI -----------
win_line = winning_line(st.session_state.board)

board_container = st.container()
for r in range(3):
    cols = board_container.columns(3, gap="small")
    for c in range(3):
        idx = r*3 + c
        label = pretty_cell(st.session_state.board[idx])
        disabled = st.session_state.game_over or st.session_state.board[idx] != EMPTY or st.session_state.mode.startswith("AI vs AI")
        with cols[c]:
            if st.button(label, key=f"cell-{idx}", disabled=disabled, use_container_width=True, help=f"Cell {r},{c}"):
                # Human move
                cp = current_player(st.session_state.board)
                if is_legal(st.session_state.board, idx):
                    st.session_state.board = play(st.session_state.board, idx, cp)
                    st.session_state.last_stats = None
                    st.rerun()

# Visual winning highlight (separate so board renders first)
if win_line:
    st.markdown(
        "<div style='margin-top:0.5rem; opacity:0.9;'>✅ Winning cells highlighted on the board.</div>",
        unsafe_allow_html=True
    )

# ----------- AI turn handling -----------
def _ai_step_for(symbol: str, algo_choice: str):
    pos, score, statobj = best_move(st.session_state.board, symbol, algo=algo_choice)
    if pos != -1 and is_legal(st.session_state.board, pos):
        st.session_state.board = play(st.session_state.board, pos, symbol)
        st.session_state.last_stats = {
            "algo": statobj.algo,
            "elapsed_ms": statobj.elapsed_ms,
            "nodes": statobj.nodes,
            "pruning_efficiency": statobj.pruning_efficiency,
        }

# Human vs AI: let AI move when it's their turn
if not st.session_state.game_over and st.session_state.mode == "Human vs AI":
    turn = current_player(st.session_state.board)
    if turn != st.session_state.human_symbol:
        _ai_step_for(turn, st.session_state.algo_ai)
        st.rerun()

# AI vs AI autoplay: one move per run to visualize step-by-step
if not st.session_state.game_over and st.session_state.mode == "AI vs AI (Auto-play)" and st.session_state.auto_play:
    turn = current_player(st.session_state.board)
    algo_choice = st.session_state.algo_x if turn == X else st.session_state.algo_o
    time.sleep(st.session_state.auto_delay)  # small delay so users can see the move
    _ai_step_for(turn, algo_choice)
    st.rerun()
