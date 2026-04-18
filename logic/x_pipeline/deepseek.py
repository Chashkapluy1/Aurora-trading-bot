"""
AI Signal Validator using DeepSeek API.
"""

import os
import json
from typing import Dict, Any
import aiohttp
from utils.stability import setup_logger

logger, error_logger = setup_logger()

class DeepSeekValidator:
    """
    AI Signal Validator using DeepSeek API.
    """
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key:
            logger.warning(
                "⚠️ DEEPSEEK_API_KEY not found! AI validation will default to SKIP."
            )

        self.api_url = "https://api.deepseek.com/chat/completions"
        self.model = "deepseek-chat"

    async def validate(
        self,
        symbol: str,
        raw_context: Dict[str, Any]
    ) -> str:
        """
        Sends request to DeepSeek to analyze the situation.
        Returns: 'long', 'short' or 'skip'.
        """
        # Fail-safe: если нет ключа — пропускаем
        if not self.api_key:
            return "skip"

        # --- SYSTEM PROMPT (финальная версия) ---
        system_prompt = """
Ты — профессиональный трейдер, системный аналитик и AI-квант уровня Senior.

Твоя задача — строго и профессионально оценить торговый сигнал
на основе предоставленного контекста (raw_context).

Используй только raw_context. Не придумывай данные.

Алгоритм оценки:
1. Проанализируй price action и скорость изменения цены.
2. Оцени рыночную структуру: HH / HL / LH / LL.
3. Определи направление и силу тренда.
4. Проверь истинность пробоя (breakout_confirmed).
5. Учитывай объёмный всплеск (volume_spike).
6. Учитывай режим рынка (trend / range / chop).
7. Проанализируй волатильность и ATR.
8. Оцени риск входа, расстояние SL и leverage.
9. Если данные слабые или неоднозначные → обязательно NO_TRADE.
10. Если сигнал силён → BUY или SELL.

Ответ строго в формате JSON:
{
  "decision": "BUY / SELL / NO_TRADE",
  "reason": "краткое объяснение"
}
"""
        # Подготовка контекста
        # Используем ensure_ascii=False для корректного отображения любых символов, если будут
        try:
            context_str = json.dumps(raw_context, indent=2, ensure_ascii=False, default=str)
        except Exception:
            context_str = str(raw_context)

        user_prompt = f"Market context for {symbol}:\n\n{context_str}"

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.05,  # максимальная точность
                    "max_tokens": 300
                }

                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }

                async with session.post(
                    self.api_url, json=payload, headers=headers
                ) as response:
                    if response.status != 200:
                        err = await response.text()
                        error_logger.error(
                            "[DeepSeek] API Error %s: %s",
                            response.status, err
                        )
                        return "skip"

                    data = await response.json()
                    content = data["choices"][0]["message"]["content"]

                    # Чистка markdown
                    content = content.replace("```json", "").replace("```", "").strip()

                    try:
                        result = json.loads(content)
                        decision = result.get("decision", "NO_TRADE").upper()
                        reason = result.get("reason", "no reason")

                        logger.info("🤖 DeepSeek Verdict %s → %s (%s)", symbol, decision, reason)

                        if decision == "BUY":
                            return "long"
                        elif decision == "SELL":
                            return "short"
                        
                        return "skip"

                    except json.JSONDecodeError:
                        error_logger.error("[DeepSeek] JSON Parse Error: %s", content)
                        return "skip"

        except Exception as e:
            error_logger.error("[DeepSeek] Critical Error: %s", e)
            return "skip"
