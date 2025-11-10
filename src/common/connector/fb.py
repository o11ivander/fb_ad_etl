import asyncio
import json
import os

import aiohttp

from consts import TIMESTAMPS_S
from enums import MediaTypeFbAd
from logger import logger
from utils import get_date_str, get_now_timestamp


class FBAdsConnector:
    REQUIRED_KEYS = ("ACCESS_TOKEN", "QUERY", "COUNTRY", "LIMIT")
    COMPONENT_NAME = "FbConnector"
    MEDIA_TYPES = [
        MediaTypeFbAd.VIDEO,
        MediaTypeFbAd.IMAGE,
        MediaTypeFbAd.MEME,
        MediaTypeFbAd.NONE,
        MediaTypeFbAd.ALL,
    ]

    def __init__(
        self,
        url: str,
        config: dict,
        path_raw_data: str,
    ):

        self.url = url
        for k in self.REQUIRED_KEYS:
            if k not in config:
                raise Exception()

        timestamp_now = get_now_timestamp()
        self.path_raw_data = f"{path_raw_data}/{timestamp_now}_fb_adds.json"
        self.file_name = f"{timestamp_now}_fb_adds.json"

        os.makedirs(os.path.dirname(self.path_raw_data) or ".", exist_ok=True)

        self.config = config

    def generate_params(self, media_type: MediaTypeFbAd):
        params = {
            "access_token": self.config["ACCESS_TOKEN"],
            "search_terms": self.config["QUERY"],
            "ad_reached_countries": [self.config["COUNTRY"]],
            "limit": self.config["LIMIT"],
            "media_type": media_type.value,
            "fields": ",".join(
                [
                    "ad_archive_id",
                    "ad_creative_bodies",
                    "ad_creation_time",
                    "ad_delivery_start_time",
                    "ad_delivery_stop_time",
                    "is_active",
                    "impressions",
                    "page_id",
                    "page_name",
                    "languages",
                    "publisher_platforms",
                    "ad_snapshot_url",
                    "ad_reached_countries",
                ]
            ),
        }

        if "ad_delivery_date_min" not in params:
            timestamp_now = get_now_timestamp()
            timestamp_min = timestamp_now - TIMESTAMPS_S["1d"] * 7
            date_now = get_date_str(timestamp=timestamp_min)
            params["ad_delivery_date_min"] = date_now

        params_clean = params.copy()
        params_clean.pop("access_token", None)

        logger.info(
            "[{component}] - Params for getting: {params}",
            params=params_clean,
            component=self.COMPONENT_NAME,
        )

        return params

    async def _get_raw_req(self, media_type: MediaTypeFbAd):
        url = self.url
        params = self.generate_params(media_type)
        logger.info(
            "[{component}] - Getting raw data from FB API",
            component=self.COMPONENT_NAME,
        )
        async with aiohttp.ClientSession() as session:
            while True:
                async with session.get(url, params=params) as resp:
                    if resp.status != 200:
                        txt = await resp.text()
                        raise RuntimeError(f"API error: {resp.status} {txt}")

                    payload = await resp.json()
                    data = payload.get("data", [])
                    for row in data:
                        row["media_type"] = media_type.value
                        yield row

                    nxt = payload.get("paging", {}).get("next")
                    if not nxt:
                        break

                    url = nxt
                    params = {}

    async def _write_local_file(self, row):
        def _append():
            with open(self.path_raw_data, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        await asyncio.to_thread(_append)

    async def _extract_media_type(self, media_type: MediaTypeFbAd):
        logger.info(
            "[{component}] - Start extracting data for media: [{media_type}]",
            component=self.COMPONENT_NAME,
            media_type=media_type.value,
        )

        async for row in self._get_raw_req(media_type):
            await self._write_local_file(row)
        logger.success(
            "[{component}] - Finish extracting data for media: [{media_type}]",
            component=self.COMPONENT_NAME,
            media_type=media_type.value,
        )

    async def extract(self):
        logger.info(
            "[{component}] - Start extracting data", component=self.COMPONENT_NAME
        )

        tasks = [
            asyncio.create_task(self._extract_media_type(media_type))
            for media_type in self.MEDIA_TYPES
        ]
        await asyncio.gather(*tasks)

        logger.success(
            "[{component}] - Finish extract data", component=self.COMPONENT_NAME
        )
