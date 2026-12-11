import asyncio
from dataclasses import dataclass, replace

from app.domain.entities.advice_profile import AdviceProfile
from app.domain.ports.advice_extractor import AdviceExtractionError, AdviceExtractor
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

ADVICE_FIELD_LABELS = {
    "amount": "số tiền dự định vay (VND)",
    "years": "thời hạn vay mong muốn (số năm, từ 1 đến 35)",
    "monthly_income": "thu nhập ròng hằng tháng của bạn/gia đình (VND)",
    "monthly_expenses": "chi tiêu sinh hoạt hằng tháng chưa gồm tiền trả nợ (VND)",
    "dependents": "số người phụ thuộc",
    "property_value": "giá trị căn nhà dự định mua (VND)",
    "own_capital": "số vốn tự có hiện tại (VND)",
    "age": "độ tuổi của người vay chính",
    "income_type": "loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều)",
}


def render_advice_questions(fields: tuple[str, ...], prompts: PromptCatalog) -> str:
    if not fields:
        return ""
    labels = ", ".join(ADVICE_FIELD_LABELS[name] for name in fields)
    return prompts.get(PromptName.ADVICE_QUESTIONS).format(fields=labels)


@dataclass(frozen=True, slots=True)
class AdviceTurn:
    answer: str
    profile: AdviceProfile
    handled: bool = True


class CollectAdviceProfileUseCase:
    """Collect and persist an AdviceProfile across chat turns using deterministic follow-up questions."""

    def __init__(self, extractor: AdviceExtractor, prompts: PromptCatalog) -> None:
        self._extractor = extractor
        self._prompts = prompts

    async def execute(
        self,
        text: str,
        profile: AdviceProfile,
        *,
        history: tuple[tuple[str, str], ...] = (),
    ) -> AdviceTurn:
        try:
            async with asyncio.timeout(10):
                extraction = await self._extractor.extract(text, profile, history=history)
        except TimeoutError as exc:
            raise AdviceExtractionError("ADVICE_EXTRACTION_TIMEOUT") from exc
        if extraction.action == "unrelated":
            return AdviceTurn("", profile, handled=False)
        if extraction.action == "cancel":
            return AdviceTurn(self._prompts.get(PromptName.ADVICE_CANCELLED), AdviceProfile())
        updated = profile.updated(extraction.updates)
        next_fields = updated.next_questions()
        if next_fields:
            return AdviceTurn(render_advice_questions(next_fields, self._prompts), updated)
        # shortcut: full backend advice assessment and 7-section reply are wired in issue #112
        return AdviceTurn(
            "Mình đã ghi nhận đầy đủ hồ sơ tư vấn vay mua nhà của bạn.",
            replace(updated, status="advised"),
        )
