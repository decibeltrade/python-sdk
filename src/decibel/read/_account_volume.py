from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ._base import BaseReader

__all__ = [
    "AccountVolume",
    "AccountVolumeReader",
]


class AccountVolume(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    account: str
    start_date: str
    end_date: str
    volume: str
    maker_volume: str
    taker_volume: str


class AccountVolumeReader(BaseReader):
    async def get_by_addr(
        self,
        *,
        sub_addr: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> AccountVolume:
        """Trading volume for a subaccount over an inclusive UTC date range.

        Args:
            sub_addr: Subaccount address.
            start_date: First day of the range, as ``YYYY-MM-DD`` (UTC). Pass with ``end_date``.
            end_date: Last day of the range, inclusive, as ``YYYY-MM-DD`` (UTC).

        Without a range, the API picks the window; the response's ``start_date`` and ``end_date``
        say which one it used. Volumes are decimal strings, so they keep full precision.
        """
        if (start_date is None) != (end_date is None):
            raise ValueError("start_date and end_date must be passed together")
        params = {"account": sub_addr}
        if start_date is not None and end_date is not None:
            params["start_date"] = start_date
            params["end_date"] = end_date
        response, _, _ = await self.get_request(
            model=AccountVolume,
            url=f"{self.config.trading_http_url}/api/v1/account_volume",
            params=params,
        )
        return response
