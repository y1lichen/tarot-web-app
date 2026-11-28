"""組提示詞並呼叫 Claude API 產生解讀；沒有 API key 時回傳暫代文字。"""

import json
import logging
from dataclasses import dataclass
from typing import List

from . import config
from .cards import load_positions
from .schemas import Card, DrawnCard


logger = logging.getLogger("uvicorn.error")


class LLMError(Exception):
    """Claude API 回傳錯誤或格式不符。"""


class LLMTimeout(LLMError):
    """Claude API 逾時。"""


@dataclass
class ReadingText:
    interpretations: List[str]  # 與輸入的三張牌同順序
    overall: str
    advice: str
    mock: bool


SYSTEM_PROMPT = """你是塔羅解讀助理，服務對象是不熟悉塔羅牌的一般使用者。
規則：
- 使用繁體中文，語氣溫和、白話，避免艱深術語。
- 依照實際抽到的牌、正逆位與牌陣位置解讀，不得改用其他牌。
- 解讀要連結使用者的問題，不只是重複通用牌義。
- 不做絕對的預言或保證，不提供醫療、法律、投資等專業建議；涉及這些領域時建議使用者諮詢專業人士。
- 解讀定位為自我反思的參考。"""

# 結構化輸出（output_config.format）：Claude 依此 JSON schema 回傳，後端再檢查欄位
READING_SCHEMA = {
    "type": "object",
    "properties": {
        "past": {"type": "string", "description": "過去位置那張牌的個別解讀，2～4 句"},
        "present": {"type": "string", "description": "現在位置那張牌的個別解讀，2～4 句"},
        "future": {"type": "string", "description": "未來趨勢位置那張牌的個別解讀，2～4 句"},
        "overall": {"type": "string", "description": "整體牌陣分析，3～5 句"},
        "advice": {"type": "string", "description": "給使用者的反思建議，2～4 句"},
    },
    "required": ["past", "present", "future", "overall", "advice"],
    "additionalProperties": False,
}
READING_FIELDS = READING_SCHEMA["required"]


def _card_block(index: int, drawn: DrawnCard, card: Card) -> str:
    pos = load_positions()[drawn.position]
    side = card.reversed if drawn.reversed else card.upright
    orientation = "逆位" if drawn.reversed else "正位"
    return "\n".join([
        f"{index}. 位置：{pos.name}（{pos.description}）",
        f"   解讀方式：{pos.llm_hint}",
        f"   牌：{card.name_zh}（{card.name_en}）{orientation}",
        f"   牌面象徵：{card.symbolism}",
        f"   關鍵字：{'、'.join(side.keywords)}",
        f"   基本牌義：{side.meaning}",
        f"   感情面向：{side.love}",
        f"   工作面向：{side.career}",
        f"   反思問題：{side.reflection}",
    ])


def build_prompt(question: str, drawn: List[DrawnCard], cards: List[Card]) -> str:
    blocks = [_card_block(i + 1, d, c) for i, (d, c) in enumerate(zip(drawn, cards))]
    return (
        f"使用者的問題：{question}\n\n"
        "牌陣：時間之流（過去、現在、未來趨勢）\n\n"
        + "\n\n".join(blocks)
        + "\n\n請依各位置的解讀方式，參考牌義資料並連結使用者的問題，"
        "以 JSON 回傳 past、present、future 三張牌的個別解讀，以及 overall 與 advice。感情與工作面向只在與問題相關時採用。"
    )


def mock_reading(question: str, drawn: List[DrawnCard], cards: List[Card]) -> ReadingText:
    positions = load_positions()
    interpretations = []
    for d, c in zip(drawn, cards):
        side = c.reversed if d.reversed else c.upright
        orientation = "逆位" if d.reversed else "正位"
        interpretations.append(
            f"【暫代文字】{c.name_zh}{orientation}出現在「{positions[d.position].name}」：{side.meaning}"
        )
    last = cards[-1].reversed if drawn[-1].reversed else cards[-1].upright
    return ReadingText(
        interpretations=interpretations,
        overall=f"【暫代文字】這是針對「{question}」的示範整體分析，尚未呼叫 LLM。",
        advice=f"【暫代文字】{last.reflection}",
        mock=True,
    )


async def generate_reading(
    question: str, drawn: List[DrawnCard], cards: List[Card]
) -> ReadingText:
    if config.USE_MOCK_LLM:
        return mock_reading(question, drawn, cards)

    import anthropic

    client = anthropic.AsyncAnthropic(
        api_key=config.ANTHROPIC_API_KEY,
        timeout=config.LLM_TIMEOUT_SECONDS,
        max_retries=1,
    )
    try:
        message = await client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=config.LLM_MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(question, drawn, cards)}],
            # 以 extra_body 傳送，不依賴特定 SDK 版本的參數名稱
            extra_body={"output_config": {"format": {"type": "json_schema", "schema": READING_SCHEMA}}},
        )
    except anthropic.APITimeoutError as e:
        logger.warning("Claude API 逾時（%s 秒）", config.LLM_TIMEOUT_SECONDS)
        raise LLMTimeout("Claude API 逾時") from e
    except anthropic.APIError as e:
        # 只記錄錯誤類型與狀態碼、訊息，不記錄 API key
        logger.warning("Claude API 錯誤：%s %s", type(e).__name__, getattr(e, "message", e))
        raise LLMError(f"Claude API 錯誤：{type(e).__name__}") from e

    text = "".join(block.text for block in message.content if block.type == "text")
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if isinstance(data, dict) and all(isinstance(data.get(f), str) and data[f].strip() for f in READING_FIELDS):
        return ReadingText(
            interpretations=[data[d.position.value] for d in drawn],
            overall=data["overall"],
            advice=data["advice"],
            mock=False,
        )
    logger.warning("Claude API 回傳的格式不符，stop_reason=%s", getattr(message, "stop_reason", None))
    raise LLMError("Claude API 回傳的格式不符")
