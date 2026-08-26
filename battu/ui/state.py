"""State dùng chung giữa các trang Streamlit."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from battu.chart import LaSo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class AppState:
    lá_số: Optional[LaSo] = None
    báo_cáo: str = ""
    bài_luận: str = ""
    model: str = "gemini-2.5-flash"
    temperature: float = 0.4
    system_prompt: str = ""
    dùng_knowledge: bool = True
    top_k_knowledge: int = 4
    thông_báo: list = field(default_factory=list)


def lấy_state() -> AppState:
    import streamlit as st  # type: ignore

    if "batthu_state" not in st.session_state:
        st.session_state.batthu_state = AppState()
    return st.session_state.batthu_state


def lấy_api_key() -> str:
    from battu.ai import lấy_api_key as _k

    return _k()


def đường_dẫn(*phần: str) -> str:
    return os.path.join(ROOT, *phần)
