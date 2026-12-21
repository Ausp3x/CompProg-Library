#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == "__main__":
    raise SystemExit(main("022-convexhulltrick", ["monotone-slope-high", "monotone-slope-low", "monotone-intercept-high", "monotone-intercept-low", "monotone-inner-slope", "monotone-max-slope-high", "monotone-max-inner-slope", "container-slope-high", "container-slope-low", "container-intercept-high", "container-intercept-low", "container-max-slope-low", "monotone-float-slope-huge", "monotone-float-intercept-tiny", "container-float-slope-huge", "rollback-slope-high", "rollback-intercept-low", "rollback-inner-slope", "rollback-max-inner-slope", "rollback-float-slope-huge", "rollback-undo-empty", "rollback-undo-exhausted", "monotone-merge-self", "per-version-high", "per-version-negative", "per-query-version", "per-query-version-negative", "per-inner-slope", "per-max-inner-slope", "per-slope-high", "static-slope-high", "static-intercept-low", "lite-monotone-merge-self", "lite-rollback-undo-empty", "lite-rollback-undo-exhausted", "lite-per-version-high", "lite-per-version-negative", "lite-per-query-version", "lite-per-query-version-negative"]))
