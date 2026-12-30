#!/usr/bin/env python3
"""
Grim Bypass Trigger Bot
------------------------
A lightweight bot that watches a directory (or a URL) for changes
and triggers a custom action whenever a new file appears or an
existing file is modified.
"""

import argparse
import logging
import os
import sys
import time
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class GrimBypassHandler(FileSystemEventHandler):
    """Event handler that runs a command when a file is created or modified."""

    def __init__(self, command):
        super().__init__()
        self.command = command

    def on_created(self, event):
        """Called when a file is created."""
        if not event.is_directory:
            logging.info(f"Created: {event.src_path}")
            self._run_command(event.src_path)

    def on_modified(self, event):
        """Called when a file is modified."""
        if not event.is_directory:
            logging.info(f"Modified: {event.src_path}")
            self._run_command(event.src_path)

    def _run_command(self, path):
        """Execute the user-provided command."""
        try:
            # Replace placeholders in the command string
            cmd = self.command % (path,)
            logging.debug(f"Running command: {cmd}")
            exit_code = os.system(cmd)
            if exit_code != 0:
                logging.warning(f"Command exited with code {exit_code}")
        except Exception as e:
            logging.error(f"Failed to run command: {e}")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Grim Bypass Trigger Bot – monitor a directory and trigger a command."
    )
    parser.add_argument(
        "path",
        help="Path to the directory to monitor",
        type=str,
    )
    parser.add_argument(
        "-c",
        "--command",
        help="Command to run on file events. Use %%s as placeholder for file path.",
        default='echo "File changed: %s"',
        type=str,
    )
    parser.add_argument(
        "-t",
        "--interval",
        help="Polling interval in seconds (default 1.0)",
        default=1.0,
        type=float,
    )
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    if not os.path.isdir(args.path):
        logging.error(f"Directory does not exist: {args.path}")
        sys.exit(1)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    event_handler = GrimBypassHandler(args.command)
    observer = Observer()
    observer.schedule(event_handler, path=args.path, recursive=True)
    observer.start()
    logging.info(f"Monitoring started on {args.path} (interval {args.interval}s)")
    try:
        while True:
            time.sleep(args.interval)
    except KeyboardInterrupt:
        logging.info("Stopping observer")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()