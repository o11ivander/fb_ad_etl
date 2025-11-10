import math
import time
from datetime import datetime

import pandas as pd


def get_now_timestamp(unit: str = "s") -> int:
    return int(time.time()) if unit == "s" else int(time.time()) * 1000


def get_date_str(timestamp: int | None = None) -> str:
    if timestamp is None:
        timestamp = get_now_timestamp()
    return datetime.utcfromtimestamp(timestamp).strftime("%Y-%m-%d")


def to_str(value: list | float | str):
    if isinstance(value, list):
        return " ".join(str(elem) for elem in value if pd.notna(elem) and elem != "")
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    return str(value).strip()


def to_timestamp(date: str):
    dt = pd.to_datetime(date, utc=True, errors="coerce")
    return (dt.view("int64") // 10**9).where(~dt.isna(), other=pd.NA)
