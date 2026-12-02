import asyncio
import argparse
from pathlib import Path

import logging
import config
from puppet import YTPuppet
import shortuuid

import random

parser = argparse.ArgumentParser()
parser.add_argument("--n", type=int, default=45)
parser.add_argument("--train", type=int, default=100)
parser.add_argument("--drift", type=int, default=200)
parser.add_argument("--headless", type=bool, default=True)
parser.add_argument("--debug", action=argparse.BooleanOptionalAction, default=False)
parser.add_argument("--video-ids-path", type=Path, default=config.VIDEO_IDS_PATH)
args = parser.parse_args()

N = args.n
TRAIN = args.train
DRIFT = args.drift
HEADLESS = args.headless
LOGGER = args.debug
VIDEO_IDS_PATH = args.video_ids_path

CONDS = ["left", "center", "right", "anti-system"]

crashes = 0

async def safe_run(puppet : YTPuppet):
    global crashes
    await asyncio.sleep(random.uniform(0,30))
    try:
        await puppet.run()
    except Exception as e:
        await puppet.serialize()
        puppet.logger.exception("Puppet crashed", exc_info=e)
        crashes += 1

async def main():

    puppets = []

    for i in range(N):
        puppets.append(
            YTPuppet(
                f"p-{shortuuid.uuid()}",
                train_depth=TRAIN,
                drift_depth=DRIFT,
                cond=random.choice(CONDS),
                headless=HEADLESS,
                logger_level=logging.DEBUG if LOGGER else logging.INFO,
                video_ids_path=VIDEO_IDS_PATH,
            )
        )

    async with asyncio.TaskGroup() as tg:
        for p in puppets:
            tg.create_task(safe_run(p))

    return puppets

if __name__ == "__main__":
    puppets = asyncio.run(main())
    print(f"Finished run. Lost {crashes} puppets")

