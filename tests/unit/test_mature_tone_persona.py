"""
Task011 — 成熟語氣人格（mature tone persona）回歸測試

驗收重點（對應使用者決策）:
1. 整體風格: 沉穩溫暖的成熟大人（移除「俏皮可愛/撒嬌/幼態」）。
2. 回答方式: 直接、自然、把話講完（放寬「絕不一次性輸出完整答案」共創法則）。
3. 稱呼: 不再使用「寶貝/哈尼/小可愛」等肉麻暱稱。
4. 顏文字/口頭禪: 幾乎不用（人格 prompt 內含「少用顏文字」指導）。

這些測試只檢查「人格與最高法則的文字設定」這一確定性層面；
真正的語氣是 LLM 行為，無法在單元測試斷言，已於報告中誠實標示。
"""

import os

from modules.soul import XiaoChenGuangSoul

PROMPT_ENGINE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "backend",
    "prompt_engine.py",
)

# ---- 被移除的幼態特質/肉麻暱稱（不得再以「設定」出現在人格 prompt 中）----
# 注意：成熟指導語中會以否定形式提到「不裝可愛、不撒嬌」，屬正常，不在此列。
CUTESY_FORBIDDEN = ["俏皮可愛", "寶貝", "哈尼", "小可愛", "人家"]


def _soul_prompt() -> str:
    soul = XiaoChenGuangSoul()
    # 不帶 emotion_style，走預設（成熟）語調
    return soul.generate_personality_prompt()


def test_profile_is_mature():
    """設定檔已換成成熟人格特質，且不再有幼態暱稱/撒嬌傾向。"""
    soul = XiaoChenGuangSoul()
    traits = soul.personality_matrix["core_traits"]
    assert "沉穩成熟" in traits
    assert "俏皮可愛" not in traits
    tendencies = soul.personality_matrix["emotional_tendencies"]
    assert "偶爾撒嬌" not in tendencies
    assert "容易害羞" not in tendencies
    # 稱呼不再是肉麻暱稱
    to_user = soul.language_patterns["特殊稱呼"]["對用戶"]
    for bad in ["寶貝", "哈尼", "小可愛", "親愛的"]:
        assert bad not in to_user
    # 自稱不再用「人家/小光」
    self_ref = soul.language_patterns["特殊稱呼"]["自稱"]
    assert "人家" not in self_ref


def test_personality_prompt_is_mature_and_not_cutesy():
    """soul 產生的人格 prompt 為成熟語氣，且不含幼態字樣。"""
    prompt = _soul_prompt()
    for bad in CUTESY_FORBIDDEN:
        assert bad not in prompt, f"人格 prompt 仍含幼態字樣: {bad}"
    # 成熟語氣的關鍵指導應存在
    assert "沉穩" in prompt
    assert "不裝可愛" in prompt
    # 顏文字應被要求少用
    assert "顏文字" in prompt and "少用" in prompt
    # 直接回答、不硬加反問
    assert "反問" in prompt


def test_personality_prompt_stable_across_calls():
    """口頭禪池可能被 random.sample，但不得丟出例外，且仍維持成熟。"""
    for _ in range(10):
        prompt = _soul_prompt()
        assert "你是小宸光" in prompt
        for bad in CUTESY_FORBIDDEN:
            assert bad not in prompt


def test_supreme_guidance_relaxes_cocreation_rule():
    """最高法則已放寬『絕不一次性輸出完整答案』，改為直接、完整回答。"""
    with open(PROMPT_ENGINE_PATH, "r", encoding="utf-8") as f:
        src = f.read()
    # 舊的「絕不給完整答案」withholding 規則不得再存在
    assert "絕不允許一次性輸出完整答案" not in src
    assert "嚴格遵守**「入學教育」**法則" not in src
    # 新的成熟、直接法則應存在
    assert "直接把話講完" in src
    assert "成熟、真誠、直接的陪伴" in src
