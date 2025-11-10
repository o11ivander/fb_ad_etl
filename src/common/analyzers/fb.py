import pandas as pd

from consts import MAX_CNT_PLATFORM_FB_AD, TIMESTAMPS_S
from logger import logger
from utils import get_now_timestamp


class CalculatorFbAdScore:
    COMPONENT = "CalculatorFbAdScores"

    def __init__(self, df_fb_ad: pd.DataFrame):
        self.df_fb_ad = df_fb_ad

    def calculate_score(self) -> pd.DataFrame:
        '''
        Calculation score for all of the Fb Ads scores - use function for
        fields(language_score, body_len_score, media_type_score, duration_score, is_active_score).

        :return: df(pd.DataFrame) with score
        '''
        logger.info(
            "[{component}] - Starting calculation score for Fb Ads",
            component=self.COMPONENT,
        )
        df = self.df_fb_ad.copy()

        df["language_score"] = df.apply(CalculatorFbAdScore._calc_lang_score, axis=1)
        df["cnt_platform_score"] = df.apply(
            CalculatorFbAdScore._calc_platform_score, axis=1
        )
        df["body_len_score"] = df.apply(
            CalculatorFbAdScore._calc_body_len_score, axis=1
        )
        df["media_type_score"] = df.apply(
            CalculatorFbAdScore._calc_media_type_score, axis=1
        )

        df["duration_score"] = df.apply(
            CalculatorFbAdScore._calc_duration_score, axis=1
        )
        df["is_active_score"] = df.apply(
            CalculatorFbAdScore._calc_is_active_score, axis=1
        )

        weights = {
            "language_score": 1.0,
            "cnt_platform_score": 1.0,
            "body_len_score": 1.0,
            "media_type_score": 1.0,
            "duration_score": 1.0,
            "is_active_score": 1.0,
        }

        df["score"] = (
            df["language_score"] * weights["language_score"]
            + df["cnt_platform_score"] * weights["cnt_platform_score"]
            + df["body_len_score"] * weights["body_len_score"]
            + df["media_type_score"] * weights["media_type_score"]
            + df["duration_score"] * weights["duration_score"]
            + df["is_active_score"] * weights["is_active_score"]
        )

        self.df_fb_ad = df
        logger.info(
            "[{component}] - Calculated score for Fb Ads", component=self.COMPONENT
        )
        return df

    @staticmethod
    def _calc_lang_score(row: pd.Series) -> float:
        '''
        Calculate language score: en -> 1 point, es(spanish) -> 0.8, fr(french) -> 0.5, else -> 0.
        :param row:
        :return:
        '''
        if row.get("language") == "en":
            return 1
        if row.get("language") == "es":
            return 0.8
        if row.get("language") == "fr":
            return 0.5
        return 0

    @staticmethod
    def _calc_platform_score(row: pd.Series) -> float:
        '''

        Calculate point from cnt of platforms;

        :param row:
        :return:
        '''
        return len(row.get("publisher_platforms", [])) / MAX_CNT_PLATFORM_FB_AD

    @staticmethod
    def _calc_body_len_score(row: pd.Series) -> float:
        '''
        Calculate body_score from len body -> 150 - best, and max 1000 - symbols.

        :param row:
        :return:
        '''
        len_body = len(row.get("body"))
        best = 150
        max_len = 1000

        if len_body <= 0:
            return 0.0

        if len_body <= best:
            return len_body / best

        return 1 - (len_body - best) / (max_len - best)

    @staticmethod
    def _calc_media_type_score(row: pd.Series) -> float:
        '''
        If video in ad - 1 point, if image - 0.5, else - 0.
        :param row:
        :return:
        '''
        media_type = row.get("media_type")
        if media_type == "video-only":
            return 1
        if media_type == "image-only":
            return 0.5
        return 0

    @staticmethod
    def _calc_duration_score(row: pd.Series) -> float:
        '''
        If duration more then 1 week -> 1 point, else - 0.

        :param row:
        :return:
        '''
        start_timestamp = row.get("delivery_timestamp")
        timestamp_now = get_now_timestamp()

        one_week_s = TIMESTAMPS_S["1h"] * 24 * 7
        duration_w = (timestamp_now - start_timestamp) // one_week_s

        if duration_w >= 1:
            return 1
        return 0

    @staticmethod
    def _calc_is_active_score(row: pd.Series) -> float:
        '''
        If ad is active - 1 point, else - 0.
        :param row:
        :return:
        '''
        duration_h = row.get("duration_h")
        if duration_h is not None:
            return 1
        return 0

    def get_best(self, cnt_top: int = 10) -> pd.DataFrame:
        logger.info(
            "[{component}] - Getting best Fb Ads [{cnt_top}]",
            component=self.COMPONENT,
            cnt_top=cnt_top,
        )
        df_sorted = self.df_fb_ad.sort_values("score", ascending=False)
        df_unique = df_sorted.drop_duplicates(subset=["page_name"], keep="first")
        logger.success(
            "[{component}] - Got best Fb Ads [{cnt_top}]",
            component=self.COMPONENT,
            cnt_top=cnt_top,
        )
        return df_unique.head(cnt_top)
