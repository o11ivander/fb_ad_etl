import asyncio

import pandas as pd

from logger import logger
from common.analyzers import CalculatorFbAdScore
from common.connector import FBAdsConnector
from common.transformers import FbAdTransformer
from config import (
    CNT_BEST_AD_RESULT,
    CONFIG_GET_ADS,
    FB_ADS_CONNECTOR_URL,
    NEED_EXTRACT,
    PATH_DIR_BEST_AD,
    PATH_DIR_CSV_NORM_DATA,
    PATH_DIR_RAW_DATA,
    PATH_FILE_EXTRACTED_RAW_DATA,
)
from utils import get_now_timestamp


async def extract_raw_data() -> tuple[str, str]:
    fb_connector = FBAdsConnector(
        url=FB_ADS_CONNECTOR_URL,
        config=CONFIG_GET_ADS,
        path_raw_data=PATH_DIR_RAW_DATA,
    )
    await fb_connector.extract()
    path_raw_data_file = fb_connector.path_raw_data
    file_name_raw_data = fb_connector.file_name

    return path_raw_data_file, file_name_raw_data


def transform_raw_data(
    path_raw_data_file: str, file_name_raw_data: str
) -> pd.DataFrame:
    fb_transformer = FbAdTransformer(path_raw_data_file)
    if file_name_raw_data is not None:
        path_csv_norm_file = f"{PATH_DIR_CSV_NORM_DATA}/{file_name_raw_data.split('/')[-1].replace('.json', '.csv')}"
    else:
        path_csv_norm_file = f"{PATH_DIR_CSV_NORM_DATA}/data.csv"
    norm_df_fb_ad = fb_transformer.normalize()

    if norm_df_fb_ad is None or norm_df_fb_ad.empty:
        raise ValueError("[Main][Transformation] - Normalized df is empty")

    norm_df_fb_ad.to_csv(path_csv_norm_file, index=False)

    return norm_df_fb_ad


def find_best_ads(norm_df_fb_ad: pd.DataFrame) -> pd.DataFrame:
    calculator_fb_ad_score = CalculatorFbAdScore(df_fb_ad=norm_df_fb_ad.copy())

    calculator_fb_ad_score.calculate_score()
    best_ad = calculator_fb_ad_score.get_best(cnt_top=CNT_BEST_AD_RESULT)
    if best_ad is None or best_ad.empty:
        raise ValueError("[Main][Get] - BestAd df is empty")

    return best_ad


async def main():
    path_raw_data_file = None
    file_name_raw_data = None

    if NEED_EXTRACT:
        try:
            path_raw_data_file, file_name_raw_data = await extract_raw_data()
        except Exception as e:
            logger.error(e)
            raise e

    if path_raw_data_file is None:
        path_raw_data_file = PATH_FILE_EXTRACTED_RAW_DATA

    if file_name_raw_data is None:
        file_name_raw_data = PATH_FILE_EXTRACTED_RAW_DATA

    try:
        norm_df_fb_ad = transform_raw_data(path_raw_data_file, file_name_raw_data)
    except ValueError as e:
        logger.error(e)
        logger.error("Stop on TRANSFORM")
        raise e

    try:
        best_ad = find_best_ads(norm_df_fb_ad)
    except ValueError as e:
        logger.error(e)
        logger.error("Stop on TRANSFORM")
        raise e

    timestamp_now = get_now_timestamp()
    best_ad.to_csv(f"{PATH_DIR_BEST_AD}/{timestamp_now}_best_ad.csv", index=False)


if __name__ == "__main__":
    asyncio.run(main())
