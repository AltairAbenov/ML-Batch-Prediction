import argparse
import time

import schedule

from add_data import add_rows
from batch_predict import logger, run_batch
from config import SCHEDULE_MINUTES


def job(simulate: int) -> None:
    try:
        if simulate > 0:
            added = add_rows(simulate)
            logger.info("Simulated %d new rows in input_data", added)
        run_batch()
    except Exception:
        logger.error("Scheduled run failed, will retry on the next run")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run batch prediction on a schedule")
    parser.add_argument("--minutes", type=int, default=SCHEDULE_MINUTES,
                        help=f"interval in minutes (default {SCHEDULE_MINUTES})")
    parser.add_argument("--simulate", type=int, default=0,
                        help="add N random rows before each run to imitate new data")
    args = parser.parse_args()

    logger.info("Scheduler started: every %d minute(s)", args.minutes)
    job(args.simulate)
    schedule.every(args.minutes).minutes.do(job, simulate=args.simulate)

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    main()
