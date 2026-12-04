from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ._base import BaseReader

__all__ = [
    "ActivityFigures",
    "ActivitySeries",
    "ActivityWindowFigures",
    "MarketActivity",
    "MarketActivityReader",
    "MarketActivityRow",
]

# /api/v1/market_activity serves camelCase keys, unlike most of the API; the aliases keep the SDK
# surface snake_case like every other model. An unmeasured figure is ``None``, never ``0``.


class ActivityWindowFigures(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    change_pct: float | None = Field(alias="changePct")
    dollar_volume: float | None = Field(alias="dollarVolume")
    prior_dollar_volume: float | None = Field(alias="priorDollarVolume")
    multiple: float | None


class ActivityFigures(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    windows: dict[str, ActivityWindowFigures]
    """Figures per look-back window, keyed by window name."""
    last_close_ms: int | None = Field(alias="lastCloseMs")
    first_close_ms: int | None = Field(alias="firstCloseMs")
    rows: int


class ActivitySeries(BaseModel):
    """The sparkline, compressed: a start time and per-point offsets in whole hours."""

    model_config = ConfigDict(populate_by_name=True)

    t0: int
    o: list[int]
    c: list[float]


class MarketActivityRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    figures: ActivityFigures
    series: ActivitySeries | None


class MarketActivity(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    produced_at: int = Field(alias="producedAt")
    interval_ms: int = Field(alias="intervalMs")
    series_days: int = Field(alias="seriesDays")
    window_days: int = Field(alias="windowDays")
    markets: dict[str, MarketActivityRow]
    """Activity per perp market, keyed by market name."""


class MarketActivityReader(BaseReader):
    async def get_all(self) -> MarketActivity:
        """Price change, dollar volume and a sparkline for every perp market in one read.

        One request covers all markets, so call it once per screen and share the result rather
        than once per market.
        """
        response, _, _ = await self.get_request(
            model=MarketActivity,
            url=f"{self.config.trading_http_url}/api/v1/market_activity",
        )
        return response
