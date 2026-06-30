import logging
import os

LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.log"
)

_logger = logging.getLogger("photo_privacy_analyzer")
_logger.setLevel(logging.DEBUG)

if not _logger.handlers:
    try:
        file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        )
        _logger.addHandler(file_handler)
    except Exception:
        # If the log file can't be created (e.g. read-only filesystem),
        # fall back to a console handler so errors are not lost silently.
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        _logger.addHandler(stream_handler)


def get_logger():
    return _logger
