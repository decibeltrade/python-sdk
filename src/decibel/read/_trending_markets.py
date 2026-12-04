from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ._base import BaseReader

__all__ = [
    "TrendingMarket",
    "TrendingMarketsReader",
    "TrendingMarketsResponse",
]


class TrendingMarket(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    market_addr: str
    rank: int
    is_new: bool


class TrendingMarketsResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    markets: list[TrendingMarket]


class TrendingMarketsReader(BaseReader):
    async def get_trending_markets(self) -> TrendingMarketsResponse:
        """The server-curated Trending list: perp and spot markets, already ranked."""
        response, _, _ = await self.get_request(
            model=TrendingMarketsResponse,
            url=f"{self.config.trading_http_url}/api/v1/trending_markets",
        )
        return response
