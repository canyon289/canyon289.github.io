#!/usr/bin/env bash
# Small script that sets up blogging environment with one command

# Always run from the repository root, regardless of where this was invoked
cd "$(dirname "$0")" || exit 1

# Kill open session
tmux kill-session -t blog 2>/dev/null || true

# Create new session
tmux new-session -d -s blog -c "$PWD"

# C-m is carriage return in tmux
tmux send-keys -t blog:0.0 'uv run pelican -r -s pelicanconf.py' C-m

# Start http server
tmux split-window -v -t blog:0.0
tmux send-keys -t blog:0.1 'cd docs && uv run python -m http.server' C-m

# Ready to blog
tmux new-window -t blog -n blog_article -c "$PWD/dev/content"
sleep 0.2
tmux send-keys -t blog:1.0 'echo "Blog preview: http://localhost:8000"' C-m
tmux select-window -t blog:1
tmux attach-session -t blog
