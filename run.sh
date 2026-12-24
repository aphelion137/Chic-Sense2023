#!/usr/bin/env bash
# ./run.sh        데모: API 키, 카메라, GPU 없이 (http://127.0.0.1:8888/demo)
# ./run.sh app    원래 앱: 카메라와 .env의 OPENWEATHER_API_KEY 필요 (http://localhost:8888)
set -euo pipefail
cd "$(dirname "$0")"
mode="${1:-demo}"
case "$mode" in demo | app) ;; *) echo "사용법: ./run.sh [demo|app]" >&2; exit 2 ;; esac

supported() { "$1" -c 'import sys; sys.exit(sys.version_info[:2] not in ((3, 9), (3, 10)))' 2>/dev/null; }

if ! { [ -x .venv/bin/python ] && supported .venv/bin/python; }; then
  python=""
  for candidate in python3.10 python3.9 python3; do
    if command -v "$candidate" >/dev/null && supported "$candidate"; then python="$candidate"; break; fi
  done
  if [ -n "$python" ]; then
    "$python" -m venv --clear .venv
  elif command -v uv >/dev/null; then
    uv venv --clear --seed -p 3.10 .venv
  else
    echo "Python 3.9 또는 3.10이 필요합니다(TensorFlow 2.10). python.org에서 설치하거나 uv를 설치해 주세요." >&2
    exit 1
  fi
fi

if ! cmp -s requirements.lock .venv/installed.lock; then
  echo "의존성을 설치합니다. 처음에는 몇 분 걸립니다."
  .venv/bin/python -m pip install -q --upgrade pip
  .venv/bin/python -m pip install -q -r requirements.lock
  cp requirements.lock .venv/installed.lock
fi

if [ "$mode" = app ]; then
  if [ -f .env ]; then set -a; . ./.env; set +a; fi
  exec .venv/bin/python app.py
fi
exec .venv/bin/python demo.py
