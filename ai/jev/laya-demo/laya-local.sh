#!/usr/bin/env bash
# One entry point for running Laya locally on CPU / Apple GPU (mps) / CUDA.
# See README.adoc for the measured numbers and the gotchas. `./laya-local.sh` prints usage.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${LAYA_DEMO_VENV:-$DIR/.venv}"
BIN="$VENV/bin"
WORK="$DIR/.tmp"
PID_FILE="$WORK/serve.pid"
PY=3.12                      # torch has no 3.14 wheel; homebrew python3 is 3.14 on this box
DEVICE="${LAYA_DEMO_DEVICE:-mps}"
PORT="${LAYA_DEMO_PORT:-8009}"

need_cmds() {
  # Fail before loading weights if a subcommand's external tool is absent.
  local c missing="" tip
  for c in "$@"; do command -v "$c" >/dev/null 2>&1 || missing="$missing $c"; done
  [ -z "$missing" ] && return 0
  echo "missing command(s):$missing" >&2
  for c in $missing; do
    case "$c" in
      uv)   tip="brew install uv   (or: curl -LsSf https://astral.sh/uv/install.sh | sh)" ;;
      curl) tip="brew install curl" ;;
      *)    tip="install it and re-run" ;;
    esac
    echo "  $c -> $tip" >&2
  done
  exit 1
}

need_venv() {
  local exes=("${@:-laya}") e
  for e in "${exes[@]}"; do
    [ -x "$BIN/$e" ] || { echo "venv missing or has no $e: run  $0 install" >&2; exit 1; }
  done
}

mkdir -p "$WORK"

usage() {
  cat <<'EOF'
Run Laya (open-source Jev-alike System One decision model) locally on CPU / Apple GPU / CUDA.

  install [cpu|cuda]     create the venv (default: cpu wheel)
  route   "<text>"       routing decision only (which checkpoint answers?)
  ask     "<text>"       typed Choice/Noul/Score answers, offline CLI
  preset  email "<txt>"  answer a shipped question preset
  bench   [cpu mps]      per-device latency table
  snake   [flags]        one real snake game, one laya forward per tick (draws live on a TTY;
                         --view forces drawing, --no-view suppresses it)
                         --sweep runs the 7-way policy table; --games N replays seeds headless
  serve   [mps] [port]   start the Jev-compatible HTTP server (background)
  call    [port]         one POST /v1/systemone against the running server
  evals   [cpu]          score evals.jsonl (accuracy / ECE / p50)
  onnx                   export fp32+INT8 ONNX and time the torch-free CPU path
  stop                   stop the background server started above

Env overrides: LAYA_DEMO_VENV, LAYA_DEMO_DEVICE, LAYA_DEMO_PORT, LAYA_DEMO_ITERS, LAYA_DEMO_ONNX_DIR.
Each subcommand's exact underlying invocation is documented in README.adoc
("子命令逐条拆解"). For the Rust/ONNX-Runtime path see ollaya.adoc — `stop` here does NOT
touch the ollaya daemon; use `ollaya stop`.
EOF
}

case "${1:-help}" in
help) usage ;;
install)
  backend="${2:-cpu}"
  need_cmds uv
  uv venv --python "$PY" "$VENV"
  uv pip install --python "$VENV/bin/python" "laya[serve,onnx]" --torch-backend="$backend"
  "$BIN/python" -c 'import torch,laya,sys;print("laya",laya.__version__,"torch",torch.__version__,"py",sys.version.split()[0],"mps",torch.backends.mps.is_available(),"cuda",torch.cuda.is_available())'
  echo "now: $0 ask \"...\""
  ;;

route)
  need_venv laya; shift
  "$BIN/laya" "$@"
  ;;

ask)
  need_venv laya; shift
  text="${1:?usage: $0 ask \"<request text>\"}"; shift || true
  "$BIN/laya" "$text" --predict --questions "$DIR/questions.json" \
    --device "$DEVICE" --json "$@"
  ;;

preset)
  need_venv laya; shift
  name="${1:?usage: $0 preset <email|guard|moderation|router|triage> \"<text>\"}"; shift
  "$BIN/laya" "${1:-}" --preset "$name" --device "$DEVICE" --json
  ;;

bench)
  need_venv python laya; shift
  # bench.py takes the device list as argv and reads LAYA_DEMO_STATE / LAYA_DEMO_ITERS itself.
  "$BIN/python" "$DIR/bench.py" "$@"
  ;;

snake)
  need_venv python laya; shift
  # snake.py reads LAYA_DEMO_DEVICE for its --device default; pass --device to override.
  "$BIN/python" "$DIR/snake.py" "$@"
  ;;

serve)
  need_cmds curl nohup; need_venv laya-serve
  DEVICE="${2:-$DEVICE}"; PORT="${3:-$PORT}"
  # laya-serve takes NO command line flags; everything is env-driven.
  LAYA_DEVICE="$DEVICE" LAYA_PRELOAD=1 LAYA_PORT="$PORT" LAYA_HOST=127.0.0.1 \
    nohup "$BIN/laya-serve" >"$WORK/serve.log" 2>&1 &
  echo $! >"$PID_FILE"
  echo "pid $(cat "$PID_FILE") device=$DEVICE port=$PORT log=$WORK/serve.log"
  echo "waiting for the model to go resident (first boot downloads ~2.2G of weights)..."
  for _ in $(seq 1 240); do
    curl -sf "http://127.0.0.1:$PORT/health" >/dev/null 2>&1 && { echo "ready"; break; }
    sleep 2
  done
  echo "then: $0 call $PORT"
  ;;

call)
  need_cmds curl
  PORT="${2:-$PORT}"
  curl -sS "http://127.0.0.1:$PORT/v1/systemone" \
    -H 'content-type: application/json' \
    -d '{
      "state": "鞋子两周后才到且尺码不对，另外我信用卡上有两笔重复扣款，请尽快退款",
      "questions": {
        "dept": {"type": "choice", "instructions": "该由哪个部门处理 `state`？",
                 "criteria": {"billing": "账单、扣款、退款", "logistics": "物流、到货、尺码退换",
                              "tech": "故障、报错", "other": "其他"}},
        "urgent": {"type": "noul", "instructions": "`state` 是否需要紧急人工介入？"}
      }}'
  echo
  ;;

evals)
  need_venv laya-evals
  DEVICE="${2:-cpu}"
  "$BIN/laya-evals" validate "$DIR/evals.jsonl"
  "$BIN/laya-evals" run "$DIR/evals.jsonl" --device "$DEVICE" --slice tag --json "$WORK/report.json"
  echo "report: $WORK/report.json"
  ;;

onnx)
  # Torch-free CPU deployment: export fp32 + INT8, then time both. ~2.1G of artifacts,
  # so they land outside the repo by default (override with LAYA_DEMO_ONNX_DIR).
  need_cmds curl
  need_venv python laya
  OUT="${LAYA_DEMO_ONNX_DIR:-$HOME/.cache/laya-demo/onnx}"
  mkdir -p "$OUT"
  [ -f "$WORK/export_onnx.py" ] || curl -fsSL -o "$WORK/export_onnx.py" \
    https://raw.githubusercontent.com/NandhaKishorM/laya/main/scripts/export_onnx.py
  # --model is a Hub REPO id: the bundle root. 'convaiinnovations/laya/multilingual' is a
  # subfolder, not a repo, and huggingface_hub rejects it with an HFValidationError.
  if [ ! -f "$OUT/laya.int8.onnx" ]; then
    "$BIN/python" "$WORK/export_onnx.py" --model convaiinnovations/laya \
      --output "$OUT/laya.onnx" --quantize 2>&1 | grep -E "Successfully|Error"
  fi
  ONNX_DIR="$OUT" "$BIN/python" "$DIR/bench_onnx.py"
  ;;

stop)
  if [ -f "$PID_FILE" ]; then
    kill "$(cat "$PID_FILE")" 2>/dev/null && rm -f "$PID_FILE" && echo "stopped"
  else
    echo "no pid file at $PID_FILE"
  fi
  ;;

*)
  echo "unknown subcommand: ${1:-<none>}" >&2
  usage >&2
  exit 1
  ;;
esac
