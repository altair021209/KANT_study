"""pytest import 경로 고정: 워크스페이스 루트 기준 src/를 sys.path 앞에
추가한다(P03 §3.1). pytest.ini pythonpath(버전 의존)에 기대지 않는다.
실행은 워크스페이스 루트에서 python3 -m pytest tests/ -v."""
import os
import sys

# src/를 import 경로 맨 앞에 고정한다
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
