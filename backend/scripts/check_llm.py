"""以 backend/.env 的設定實際呼叫 Claude 一次，確認 LLM 串接可用。

在 backend/ 資料夾執行（需先啟用 venv）：
    python scripts/check_llm.py
    python scripts/check_llm.py "我該如何準備期末考？"

不需要啟動伺服器；會消耗少量 API 額度。
"""

import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config  # noqa: E402
from app.cards import get_card  # noqa: E402
from app.llm import LLMError, generate_reading  # noqa: E402
from app.schemas import DrawnCard  # noqa: E402


def main() -> int:
    if config.USE_MOCK_LLM:
        print("目前是暫代解讀模式：backend/.env 沒有 ANTHROPIC_API_KEY，或 USE_MOCK_LLM=true。")
        return 1

    question = sys.argv[1] if len(sys.argv) > 1 else "我應該如何面對目前的工作壓力？"
    drawn = [
        DrawnCard(card_id="major-00", position="past", reversed=False),
        DrawnCard(card_id="cups-02", position="present", reversed=True),
        DrawnCard(card_id="swords-10", position="future", reversed=False),
    ]
    cards = [get_card(d.card_id) for d in drawn]

    print(f"模型：{config.ANTHROPIC_MODEL}")
    print(f"問題：{question}")
    start = time.perf_counter()
    try:
        text = asyncio.run(generate_reading(question, drawn, cards))
    except LLMError as e:
        print(f"失敗（{time.perf_counter() - start:.1f} 秒）：{e}；原因：{e.__cause__!r}")
        return 1
    print(f"成功（{time.perf_counter() - start:.1f} 秒），mock={text.mock}\n")
    for d, c, t in zip(drawn, cards, text.interpretations):
        print(f"【{d.position.value}】{c.name_zh}{'逆位' if d.reversed else '正位'}\n{t}\n")
    print(f"【整體分析】\n{text.overall}\n\n【反思建議】\n{text.advice}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
