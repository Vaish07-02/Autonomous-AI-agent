"""Start here: python main.py "your goal" """
import sys
from datetime import datetime
from pathlib import Path

from agent import run_agent


class Tee:
    """Sends printed text to the screen and to a log file at once."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for stream in self.streams:
            stream.write(text)

    def flush(self):
        for stream in self.streams:
            stream.flush()


def main():
    if len(sys.argv) < 2:
        print('Usage: python main.py "your goal"')
        sys.exit(1)

    goal = " ".join(sys.argv[1:])
    Path("logs").mkdir(exist_ok=True)
    log_path = Path("logs") / f"run_{datetime.now():%Y%m%d_%H%M%S}.txt"

    with open(log_path, "w", encoding="utf-8") as log_file:
        sys.stdout = Tee(sys.__stdout__, log_file)
        try:
            print(f"GOAL: {goal}")
            report = run_agent(goal)
            print("\nFINAL REPORT\n")
            print(report)
        except Exception as error:
            print(f"AGENT STOPPED: {type(error).__name__}: {error}")
        finally:
            sys.stdout = sys.__stdout__

    print(f"\nSaved log to {log_path}")


if __name__ == "__main__":
    main()