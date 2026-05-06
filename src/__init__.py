
import logging

import sys

import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore", UserWarning)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)

to_skip = ["httpx", "httpcore", "openai", "huggingface_hub"]
for lib in to_skip:
    logging.getLogger(lib).setLevel(logging.WARNING)

logger = logging.getLogger("LocalTTSStack")


# def get_args():
#     import argparse

#     parser = argparse.ArgumentParser(description="Local TTS Stack Orchestrator")
#     return parser.parse_args()


__all__ = ["logger"]#"get_args"]
