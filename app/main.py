from .httpx_data_logger import init_http_logging

init_http_logging()

from app.ai.client import agent_loop
import logging
import argparse


logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.DEBUG,
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    print(agent_loop(args.p))


if __name__ == "__main__":
    main()
