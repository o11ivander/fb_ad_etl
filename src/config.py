import os

# =========== APP CONFIG ================
NEED_EXTRACT = True
CNT_BEST_AD_RESULT = 10


# =========== FB CONNECTOR CONFIG =========================
FB_ADS_CONNECTOR_URL = "https://graph.facebook.com/v24.0/ads_archive"
CONFIG_GET_ADS = {
    "ACCESS_TOKEN": os.getenv("ACCESS_TOKEN"),
    "QUERY": "microlearning",
    "COUNTRY": "US",
    "LIMIT": 100,
}


# ========= PATHS ==============
PATH_DIR_RAW_DATA = "./data/raw"
PATH_FILE_EXTRACTED_RAW_DATA = "./data/raw/1762655308_fb_adds.json"
PATH_DIR_CSV_NORM_DATA = "./data/csv"
PATH_DIR_BEST_AD = "./data/best"


# ====== LOGS ======
LOG_DIR = "logs"
MAX_FILE_SIZE_BEFORE_ROTATION = "500 MB"
SCREEN_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS!UTC} - {time:x}</green> |"
    " <level>{level}</level> | <cyan>{file}:{function}:{line}</cyan> |"
    " <level>{message}</level>"
)

FILE_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS!UTC} - {time:x} | {level} |"
    " {file}:{function}:{line} | {message}"
)
