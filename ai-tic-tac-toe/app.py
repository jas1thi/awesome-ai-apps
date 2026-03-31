"""
AI Tic-Tac-Toe: Play against an AI that explains its strategic thinking.
Inspired by autonomous game-playing agents in awesome-llm-apps.
Run with: streamlit run app.py
"""

import streamlit as st
import random
import copy
import json
import os
import sys
import math
import time
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AI Tic-Tac-Toe", page_icon="🎮", layout="wide")

inject_theme()

# ---------------------------------------------------------------------------
# Color themes
# ---------------------------------------------------------------------------
THEMES = {
    "Classic Blue": {
        "bg": "#f0f4ff",
        "cell": "#ffffff",
        "cell_hover": "#e0e7ff",
        "x_color": "#6366f1",
        "o_color": "#ec4899",
        "border": "#c7d2fe",
        "win_bg": "#dcfce7",
        "text": "#1e293b",
    },
    "Sunset Orange": {
        "bg": "#fff7ed",
        "cell": "#ffffff",
        "cell_hover": "#ffedd5",
        "x_color": "#ea580c",
        "o_color": "#d97706",
        "border": "#fed7aa",
        "win_bg": "#fef3c7",
        "text": "#1e293b",
    },
    "Forest Green": {
        "bg": "#f0fdf4",
        "cell": "#ffffff",
        "cell_hover": "#dcfce7",
        "x_color": "#16a34a",
        "o_color": "#0891b2",
        "border": "#bbf7d0",
        "win_bg": "#d1fae5",
        "text": "#1e293b",
    },
    "Purple Haze": {
        "bg": "#faf5ff",
        "cell": "#ffffff",
        "cell_hover": "#f3e8ff",
        "x_color": "#9333ea",
        "o_color": "#ec4899",
        "border": "#e9d5ff",
        "win_bg": "#f3e8ff",
        "text": "#1e293b",
    },
    "Monochrome": {
        "bg": "#f8fafc",
        "cell": "#ffffff",
        "cell_hover": "#f1f5f9",
        "x_color": "#1e293b",
        "o_color": "#64748b",
        "border": "#cbd5e1",
        "win_bg": "#e2e8f0",
        "text": "#1e293b",
    },
}

# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
def init_state():
    defaults = {
        "board": [["" for _ in range(3)] for _ in range(3)],
        "current_player": "X",
        "game_over": False,
        "winner": None,
        "winning_cells": [],
        "player_symbol": "X",
        "ai_symbol": "O",
        "who_first": "Player",
        "difficulty": "Medium",
        "commentary": [],
        "stats": {"wins": 0, "losses": 0, "draws": 0, "streak": 0, "best_streak": 0},
        "history": [],
        "current_game_moves": [],
        "replay_game": None,
        "replay_step": 0,
        "theme": "Classic Blue",
        "openai_api_key": "",
        "celebrating": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def new_game():
    st.session_state.board = [["" for _ in range(3)] for _ in range(3)]
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.winning_cells = []
    st.session_state.commentary = []
    st.session_state.current_game_moves = []
    st.session_state.celebrating = False
    if st.session_state.who_first == "Player":
        st.session_state.current_player = st.session_state.player_symbol
    else:
        st.session_state.current_player = st.session_state.ai_symbol


# ---------------------------------------------------------------------------
# Win / draw detection
# ---------------------------------------------------------------------------
def check_winner(board):
    lines = []
    for i in range(3):
        lines.append(((i, 0), (i, 1), (i, 2)))  # rows
        lines.append(((0, i), (1, i), (2, i)))  # cols
    lines.append(((0, 0), (1, 1), (2, 2)))  # diag
    lines.append(((0, 2), (1, 1), (2, 0)))  # anti-diag
    for cells in lines:
        vals = [board[r][c] for r, c in cells]
        if vals[0] and vals[0] == vals[1] == vals[2]:
            return vals[0], list(cells)
    return None, []


def is_draw(board):
    return all(board[r][c] != "" for r in range(3) for c in range(3))


def get_empty(board):
    return [(r, c) for r in range(3) for c in range(3) if board[r][c] == ""]


# ---------------------------------------------------------------------------
# Minimax
# ---------------------------------------------------------------------------
def minimax(board, depth, is_maximizing, ai_sym, pl_sym, alpha=-math.inf, beta=math.inf):
    winner, _ = check_winner(board)
    if winner == ai_sym:
        return 10 - depth
    if winner == pl_sym:
        return depth - 10
    if is_draw(board):
        return 0

    if is_maximizing:
        best = -math.inf
        for r, c in get_empty(board):
            board[r][c] = ai_sym
            val = minimax(board, depth + 1, False, ai_sym, pl_sym, alpha, beta)
            board[r][c] = ""
            best = max(best, val)
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return best
    else:
        best = math.inf
        for r, c in get_empty(board):
            board[r][c] = pl_sym
            val = minimax(board, depth + 1, True, ai_sym, pl_sym, alpha, beta)
            board[r][c] = ""
            best = min(best, val)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return best


def best_minimax_move(board, ai_sym, pl_sym, perfect=True):
    """Return (row, col) for the best minimax move.
    If perfect=False (Medium), occasionally pick a sub-optimal move."""
    moves = get_empty(board)
    if not moves:
        return None

    scored = []
    for r, c in moves:
        b = copy.deepcopy(board)
        b[r][c] = ai_sym
        score = minimax(b, 0, False, ai_sym, pl_sym)
        scored.append((score, r, c))

    scored.sort(key=lambda x: -x[0])

    if perfect:
        return (scored[0][1], scored[0][2])

    # Medium: pick from top moves with some randomness
    if len(scored) >= 3 and random.random() < 0.25:
        pick = random.choice(scored[:3])
    elif len(scored) >= 2 and random.random() < 0.15:
        pick = scored[1]
    else:
        pick = scored[0]
    return (pick[1], pick[2])


# ---------------------------------------------------------------------------
# GPT-4o AI move (Hard mode)
# ---------------------------------------------------------------------------
def gpt_move(board, ai_sym, pl_sym, api_key):
    """Ask GPT-4o to pick a move and explain its reasoning."""
    display_board = ""
    for r in range(3):
        row_str = ""
        for c in range(3):
            cell = board[r][c] if board[r][c] else f"({r},{c})"
            row_str += f" {cell:^5} "
            if c < 2:
                row_str += "|"
        display_board += row_str + "\n"
        if r < 2:
            display_board += "-" * 23 + "\n"

    prompt = f"""You are an expert Tic-Tac-Toe strategist. You are playing as '{ai_sym}'.
Your opponent is '{pl_sym}'.

Current board (empty cells show their coordinates as (row,col)):
{display_board}

Available moves: {get_empty(board)}

Analyze the board and pick the BEST move. Respond with valid JSON only:
{{
  "row": <int 0-2>,
  "col": <int 0-2>,
  "reasoning": "<2-3 sentences explaining your strategy, what you're trying to do, and what you think the opponent is planning>"
}}"""

    try:
        client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
        response = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=[
                {"role": "system", "content": "You are a Tic-Tac-Toe game AI. Respond in valid JSON. Always respond with valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=300,
        )
        text = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
        data = json.loads(text)
        r, c = int(data["row"]), int(data["col"])
        reasoning = data.get("reasoning", "No explanation provided.")
        if board[r][c] == "":
            return (r, c), reasoning
        # If GPT picks an invalid cell, fall back to minimax
        move = best_minimax_move(board, ai_sym, pl_sym, perfect=True)
        return move, reasoning + " (Note: AI picked an occupied cell, used fallback.)"
    except Exception as e:
        # Fallback to minimax on any error
        move = best_minimax_move(board, ai_sym, pl_sym, perfect=True)
        return move, f"AI strategist unavailable ({type(e).__name__}), used minimax fallback."


# ---------------------------------------------------------------------------
# AI move dispatcher
# ---------------------------------------------------------------------------
def ai_move():
    board = st.session_state.board
    ai_sym = st.session_state.ai_symbol
    pl_sym = st.session_state.player_symbol
    difficulty = st.session_state.difficulty

    commentary = None

    if difficulty == "Easy":
        moves = get_empty(board)
        move = random.choice(moves) if moves else None
        commentary = "I picked a random spot. Good luck!"
    elif difficulty == "Medium":
        move = best_minimax_move(board, ai_sym, pl_sym, perfect=False)
        commentary = "Hmm, let me think... I used a mix of strategy and intuition."
    elif difficulty == "Hard (AI Strategist)":
        api_key = st.session_state.openai_api_key
        if api_key:
            move, commentary = gpt_move(board, ai_sym, pl_sym, api_key)
        else:
            move = best_minimax_move(board, ai_sym, pl_sym, perfect=True)
            commentary = "No API key set -- using perfect minimax instead of AI strategist."
    else:  # Impossible
        move = best_minimax_move(board, ai_sym, pl_sym, perfect=True)
        commentary = "I calculated every possible outcome. You cannot beat me."

    if move:
        r, c = move
        board[r][c] = ai_sym
        st.session_state.current_game_moves.append({"player": ai_sym, "row": r, "col": c})
        if commentary:
            st.session_state.commentary.append({"role": "ai", "text": commentary})

        winner, cells = check_winner(board)
        if winner:
            st.session_state.game_over = True
            st.session_state.winner = winner
            st.session_state.winning_cells = cells
            record_result(winner)
        elif is_draw(board):
            st.session_state.game_over = True
            st.session_state.winner = None
            st.session_state.winning_cells = []
            record_result(None)
        else:
            st.session_state.current_player = pl_sym


# ---------------------------------------------------------------------------
# Record game result
# ---------------------------------------------------------------------------
def record_result(winner):
    stats = st.session_state.stats
    pl = st.session_state.player_symbol
    if winner == pl:
        stats["wins"] += 1
        stats["streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        result = "Win"
    elif winner is None:
        stats["draws"] += 1
        stats["streak"] = 0
        result = "Draw"
    else:
        stats["losses"] += 1
        stats["streak"] = 0
        result = "Loss"

    st.session_state.history.append({
        "result": result,
        "difficulty": st.session_state.difficulty,
        "player_symbol": st.session_state.player_symbol,
        "moves": list(st.session_state.current_game_moves),
    })


# ---------------------------------------------------------------------------
# Handle cell click
# ---------------------------------------------------------------------------
def cell_click(r, c):
    if st.session_state.game_over:
        return
    if st.session_state.board[r][c] != "":
        return
    if st.session_state.current_player != st.session_state.player_symbol:
        return

    st.session_state.board[r][c] = st.session_state.player_symbol
    st.session_state.current_game_moves.append({
        "player": st.session_state.player_symbol, "row": r, "col": c,
    })

    winner, cells = check_winner(st.session_state.board)
    if winner:
        st.session_state.game_over = True
        st.session_state.winner = winner
        st.session_state.winning_cells = cells
        st.session_state.celebrating = True
        record_result(winner)
        return

    if is_draw(st.session_state.board):
        st.session_state.game_over = True
        st.session_state.winner = None
        st.session_state.winning_cells = []
        record_result(None)
        return

    st.session_state.current_player = st.session_state.ai_symbol
    ai_move()


# ---------------------------------------------------------------------------
# Inject custom CSS
# ---------------------------------------------------------------------------
def inject_css():
    theme = THEMES[st.session_state.theme]
    st.markdown(f"""
    <style>
    /* Game cell buttons */
    div[data-testid="stHorizontalBlock"] > div > div > div > div > button {{
        width: 100% !important;
        aspect-ratio: 1 / 1;
        font-size: 3rem !important;
        font-weight: 900 !important;
        border: 3px solid {theme["border"]} !important;
        border-radius: 12px !important;
        background-color: {theme["cell"]} !important;
        color: {theme["text"]} !important;
        transition: all 0.2s ease !important;
        min-height: 100px !important;
    }}
    div[data-testid="stHorizontalBlock"] > div > div > div > div > button:hover {{
        background-color: {theme["cell_hover"]} !important;
        transform: scale(1.03);
    }}
    /* Title styling */
    .game-title {{
        text-align: center;
        font-size: 2.5rem;
        font-weight: 900;
        background: linear-gradient(90deg, {theme["x_color"]}, {theme["o_color"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }}
    .game-subtitle {{
        text-align: center;
        color: #888;
        margin-bottom: 1.5rem;
    }}
    /* Commentary bubble */
    .ai-bubble {{
        background: {theme["cell"]};
        border-left: 4px solid {theme["border"]};
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
        color: {theme["text"]};
    }}
    /* Stats card */
    .stat-card {{
        background: {theme["cell"]};
        border: 1px solid {theme["border"]};
        border-radius: 10px;
        padding: 16px;
        text-align: center;
    }}
    .stat-number {{
        font-size: 2rem;
        font-weight: 900;
        color: {theme["o_color"]};
    }}
    .stat-label {{
        font-size: 0.85rem;
        color: #999;
        text-transform: uppercase;
    }}
    /* Win cell highlight */
    .win-cell {{
        background-color: {theme["win_bg"]} !important;
        box-shadow: 0 0 15px {theme["border"]} !important;
    }}
    </style>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Render the board
# ---------------------------------------------------------------------------
def render_board():
    theme = THEMES[st.session_state.theme]
    board = st.session_state.board
    winning = st.session_state.winning_cells

    for r in range(3):
        cols = st.columns(3, gap="small")
        for c in range(3):
            with cols[c]:
                cell_val = board[r][c]
                is_winning = (r, c) in winning

                if cell_val == "X":
                    display = "X"
                    color = theme["x_color"]
                elif cell_val == "O":
                    display = "O"
                    color = theme["o_color"]
                else:
                    display = " "
                    color = theme["text"]

                # Build label with color
                if cell_val:
                    label = f":{display}:"
                    if is_winning:
                        label = f"**{display}**"
                    else:
                        label = display
                else:
                    label = " "

                disabled = (
                    st.session_state.game_over
                    or cell_val != ""
                    or st.session_state.current_player != st.session_state.player_symbol
                )

                st.button(
                    label,
                    key=f"cell_{r}_{c}",
                    on_click=cell_click,
                    args=(r, c),
                    disabled=disabled,
                    use_container_width=True,
                )


# ---------------------------------------------------------------------------
# Render replay board
# ---------------------------------------------------------------------------
def render_replay_board(moves, step):
    theme = THEMES[st.session_state.theme]
    board = [["" for _ in range(3)] for _ in range(3)]
    for i, m in enumerate(moves[:step]):
        board[m["row"]][m["col"]] = m["player"]

    for r in range(3):
        cols = st.columns(3, gap="small")
        for c in range(3):
            with cols[c]:
                cell_val = board[r][c]
                if cell_val:
                    label = cell_val
                else:
                    label = " "
                st.button(label, key=f"replay_{r}_{c}_{step}", disabled=True, use_container_width=True)


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------
def main():
    inject_css()

    # Title
    app_header("AI Tic-Tac-Toe", "Play against an AI that explains its strategic thinking", "creative")

    # ---- Sidebar: Settings ----
    with st.sidebar:
        st.header("Game Settings")

        theme = st.selectbox("Color Theme", list(THEMES.keys()), index=list(THEMES.keys()).index(st.session_state.theme))
        if theme != st.session_state.theme:
            st.session_state.theme = theme
            st.rerun()

        difficulty = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard (AI Strategist)", "Impossible"],
            index=["Easy", "Medium", "Hard (AI Strategist)", "Impossible"].index(st.session_state.difficulty),
        )
        st.session_state.difficulty = difficulty

        if difficulty == "Hard (AI Strategist)":
            api_key = st.text_input("OpenRouter API Key", type="password", value=st.session_state.openai_api_key, help="Your OpenRouter API key (openrouter.ai)")
            st.session_state.openai_api_key = api_key
            if not api_key:
                st.warning("Enter an OpenRouter API key for AI strategic commentary. Without it, minimax is used as fallback.")

        symbol = st.radio("Play as", ["X", "O"], horizontal=True,
                          index=0 if st.session_state.player_symbol == "X" else 1)

        who_first = st.radio("Who goes first?", ["Player", "AI"], horizontal=True,
                             index=0 if st.session_state.who_first == "Player" else 1)

        if st.button("New Game", use_container_width=True, type="primary"):
            st.session_state.player_symbol = symbol
            st.session_state.ai_symbol = "O" if symbol == "X" else "X"
            st.session_state.who_first = who_first
            new_game()
            # If AI goes first, make its move
            if who_first == "AI":
                st.session_state.current_player = st.session_state.ai_symbol
                ai_move()
            st.rerun()

        st.divider()

        # Difficulty descriptions
        descs = {
            "Easy": "Random moves. Great for warming up!",
            "Medium": "Uses strategy but makes occasional mistakes.",
            "Hard (AI Strategist)": "GPT-4o analyzes the board and explains its moves.",
            "Impossible": "Perfect play. You literally cannot win.",
        }
        st.info(descs.get(difficulty, ""))

        st.divider()
        st.caption("Built with Streamlit + OpenRouter")

    # ---- Main content ----
    board_col, commentary_col = st.columns([3, 2], gap="large")

    with board_col:
        # Status bar
        if st.session_state.game_over:
            winner = st.session_state.winner
            if winner == st.session_state.player_symbol:
                st.success("You win! Congratulations!", icon="🏆")
                if st.session_state.celebrating:
                    st.balloons()
                    st.session_state.celebrating = False
            elif winner == st.session_state.ai_symbol:
                st.error("AI wins! Better luck next time.", icon="🤖")
            else:
                st.warning("It's a draw!", icon="🤝")
        else:
            if st.session_state.current_player == st.session_state.player_symbol:
                st.info(f"Your turn ({st.session_state.player_symbol})", icon="👆")
            else:
                st.info(f"AI is thinking ({st.session_state.ai_symbol})...", icon="🤔")

        # Render board
        render_board()

        # Quick new game button under board
        if st.session_state.game_over:
            if st.button("Play Again", use_container_width=True, type="primary"):
                new_game()
                if st.session_state.who_first == "AI":
                    st.session_state.current_player = st.session_state.ai_symbol
                    ai_move()
                st.rerun()

    with commentary_col:
        st.subheader("AI Commentary")
        if st.session_state.commentary:
            for msg in st.session_state.commentary:
                st.markdown(f'<div class="ai-bubble">🤖 {msg["text"]}</div>', unsafe_allow_html=True)
        else:
            if st.session_state.difficulty == "Hard (AI Strategist)":
                st.caption("AI will share its strategic thinking here after each move...")
            else:
                st.caption("AI commentary is most detailed in Hard (AI Strategist) mode.")

    st.divider()

    # ---- Stats ----
    st.subheader("Game Stats")
    stats = st.session_state.stats
    total = stats["wins"] + stats["losses"] + stats["draws"]
    win_rate = (stats["wins"] / total * 100) if total > 0 else 0

    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total}</div><div class="stat-label">Games Played</div></div>', unsafe_allow_html=True)
    with s2:
        st.markdown(f'<div class="stat-card"><div class="stat-number" style="color:#4caf50">{stats["wins"]}</div><div class="stat-label">Wins</div></div>', unsafe_allow_html=True)
    with s3:
        st.markdown(f'<div class="stat-card"><div class="stat-number" style="color:#f44336">{stats["losses"]}</div><div class="stat-label">Losses</div></div>', unsafe_allow_html=True)
    with s4:
        st.markdown(f'<div class="stat-card"><div class="stat-number" style="color:#ff9800">{stats["draws"]}</div><div class="stat-label">Draws</div></div>', unsafe_allow_html=True)
    with s5:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{win_rate:.0f}%</div><div class="stat-label">Win Rate</div></div>', unsafe_allow_html=True)

    streak_col1, streak_col2 = st.columns(2)
    with streak_col1:
        st.metric("Current Streak", f"{stats['streak']} wins")
    with streak_col2:
        st.metric("Best Streak", f"{stats['best_streak']} wins")

    # ---- Game History ----
    st.divider()
    st.subheader("Game History")

    if st.session_state.history:
        for i, game in enumerate(reversed(st.session_state.history)):
            idx = len(st.session_state.history) - 1 - i
            result_emoji = {"Win": "🏆", "Loss": "😞", "Draw": "🤝"}.get(game["result"], "")
            with st.expander(f"Game {idx + 1}: {result_emoji} {game['result']} | {game['difficulty']} | Playing as {game['player_symbol']}"):
                if game["moves"]:
                    max_step = len(game["moves"])
                    step = st.slider(
                        "Move", 0, max_step, max_step,
                        key=f"replay_slider_{idx}",
                    )
                    render_replay_board(game["moves"], step)
                    if step == 0:
                        st.caption("Empty board - slide right to replay moves.")
                    elif step <= max_step:
                        last = game["moves"][step - 1]
                        st.caption(f"Move {step}: {last['player']} played at ({last['row']}, {last['col']})")
                else:
                    st.caption("No moves recorded.")
    else:
        st.caption("No games played yet. Start a game from the sidebar!")


# ---------------------------------------------------------------------------
# Handle AI-first turn on initial load
# ---------------------------------------------------------------------------
if (
    not st.session_state.game_over
    and st.session_state.current_player == st.session_state.ai_symbol
    and all(st.session_state.board[r][c] == "" for r in range(3) for c in range(3))
    and st.session_state.who_first == "AI"
    and not st.session_state.current_game_moves
):
    ai_move()

main()
