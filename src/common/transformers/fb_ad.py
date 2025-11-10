import json

import pandas as pd

from consts import FB_AD_NORM_COLUMNS
from logger import logger
from utils import detect_lang
from utils.general import to_str, to_timestamp


class FbAdTransformer:
    COMPONENT = "FbAdTransformer"

    def __init__(self, raw_fb_ad_data_path: str):
        self.raw_fb_ad_data_path = raw_fb_ad_data_path
        self.df_raw_fb_ad: pd.DataFrame = self._load_raw()

    def _load_raw(self) -> pd.DataFrame:
        records = []
        with open(self.raw_fb_ad_data_path, encoding="utf-8") as f:
            for line in f:
                _line = line.strip()
                if not _line:
                    continue
                try:
                    records.append(json.loads(_line))
                except json.JSONDecodeError:
                    logger.error(
                        "[{component}] - Read and decode raw json",
                        component=self.COMPONENT,
                    )
                    continue

        return pd.DataFrame.from_records(records)

    def _pick_language(self, row: pd.Series) -> str:
        langs = row.get("languages")
        if isinstance(langs, list) and len(langs) > 0 and langs[0]:
            return str(langs[0]).lower()

        ad_body_text = to_str(
            row.get("ad_creative_bodies") or row.get("ad_creative_body")
        )
        page_name = to_str(row.get("page_name"))
        if not ad_body_text:
            return detect_lang(page_name)
        try:
            return detect_lang(ad_body_text)
        except Exception:
            return pd.NA

    def _map_media(self, row: pd.Series) -> str:
        mt = str(row.get("media_type", "")).upper()

        if mt in ["IMAGE", "MEME"]:
            return "image-only"
        if mt == "VIDEO":
            return "video-only"
        if mt == "NONE":
            return "none"
        return "none"

    def _get_ad_id(self, row: pd.Series) -> str:
        return row.get("ad_archive_id") or row.get("id")

    def normalize(self) -> pd.DataFrame:
        logger.info(
            "[{component}] - Starting normalization for raw df",
            component=self.COMPONENT,
        )
        df = self.df_raw_fb_ad.copy()

        df["ad_id"] = df.apply(self._get_ad_id, axis=1)

        df["body"] = df.apply(
            lambda r: to_str(r.get("ad_creative_bodies") or r.get("ad_creative_body")),
            axis=1,
        )

        df["create_timestamp"] = to_timestamp(df.get("ad_creation_time"))
        df["delivery_timestamp"] = to_timestamp(df.get("ad_delivery_start_time"))
        df["stop_timestamp"] = to_timestamp(df.get("ad_delivery_stop_time"))

        df["language"] = df.apply(self._pick_language, axis=1)

        df["__media_rank"] = (
            df["media_type"]
            .map({"ALL": 1, "UNKNOWN": 0, "NONE": 0, "IMAGE": 0, "MEME": 0, "VIDEO": 0})
            .fillna(0)
        )

        df["media_type"] = df.apply(self._map_media, axis=1)
        df = df.sort_values(
            by=["ad_id", "__media_rank", "delivery_timestamp"],
            ascending=[True, True, False],
        )
        df = df.drop_duplicates(subset=["ad_id"], keep="first").drop(
            columns=["__media_rank"]
        )
        df["duration_hours"] = (
            df["stop_timestamp"] - df["delivery_timestamp"]
        ) / 3600 + 24

        cols = [c for c in FB_AD_NORM_COLUMNS if c in df.columns]
        logger.success(
            "[{component}] - Normalization for raw df", component=self.COMPONENT
        )
        return df[cols]
