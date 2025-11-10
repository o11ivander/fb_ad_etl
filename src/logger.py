"""Prepare and config loguru logger"""

import sys
from datetime import datetime

from loguru import logger

from config import FILE_FORMAT, LOG_DIR, MAX_FILE_SIZE_BEFORE_ROTATION, SCREEN_FORMAT

logger.remove()
logfile_name = f"{LOG_DIR}/{datetime.now().strftime('%Y-%m-%d_%H:%M:%S')}.log"

logger.add(sys.stdout, format=SCREEN_FORMAT, colorize=True)
logger.add(
    logfile_name,
    format=FILE_FORMAT,
    rotation=MAX_FILE_SIZE_BEFORE_ROTATION,
    compression="zip",
)
