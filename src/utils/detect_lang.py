from langdetect import DetectorFactory, detect

DetectorFactory.seed = 0


def detect_lang(body: str) -> str:
    return detect(body)
