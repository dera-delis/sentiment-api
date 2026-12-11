from __future__ import annotations

import logging
from dataclasses import dataclass

import httpx
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from app.config import Settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SentimentResult:
    label: str
    confidence: float


class SentimentService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._vader = SentimentIntensityAnalyzer()

    def _analyze_with_hf(self, text: str) -> SentimentResult | None:
        if not self._settings.hf_token:
            return None

        url = f"{self._settings.hf_api_url.rstrip('/')}/{self._settings.model_name}"
        headers = {"Authorization": f"Bearer {self._settings.hf_token}"}

        try:
            response = httpx.post(
                url,
                headers=headers,
                json={"inputs": text},
                timeout=self._settings.hf_timeout,
            )
            response.raise_for_status()
            data = response.json()
        except Exception as exc:
            logger.warning("HF Inference API failed, falling back to VADER: %s", exc)
            return None

        scores = data[0] if isinstance(data, list) and data and isinstance(data[0], list) else data
        if not isinstance(scores, list):
            return None

        score_map = {
            str(item.get("label", "")).upper(): float(item.get("score", 0.0))
            for item in scores
            if isinstance(item, dict)
        }
        positive = score_map.get("POSITIVE", 0.0)
        negative = score_map.get("NEGATIVE", 0.0)

        diff = abs(positive - negative)
        if diff <= self._settings.neutral_margin:
            return SentimentResult(label="neutral", confidence=max(0.0, 1.0 - diff))

        if positive >= negative:
            return SentimentResult(label="positive", confidence=positive)

        return SentimentResult(label="negative", confidence=negative)

    def _analyze_with_vader(self, text: str) -> SentimentResult:
        scores = self._vader.polarity_scores(text)
        compound = float(scores.get("compound", 0.0))

        if abs(compound) <= self._settings.neutral_margin:
            return SentimentResult(label="neutral", confidence=max(0.0, 1.0 - abs(compound)))

        confidence = min(1.0, max(0.0, (abs(compound) + 1.0) / 2.0))
        if compound > 0:
            return SentimentResult(label="positive", confidence=confidence)

        return SentimentResult(label="negative", confidence=confidence)

    def analyze(self, text: str) -> SentimentResult:
        hf_result = self._analyze_with_hf(text)
        if hf_result is not None:
            return hf_result
        return self._analyze_with_vader(text)
