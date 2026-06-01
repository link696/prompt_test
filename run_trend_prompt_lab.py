#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
RUNNER_PATH = PROJECT_DIR / "trend_prompt_lab" / "run.py"
DEFAULT_GAME_ESSENTIAL = "/绝对路径/game_essential.json"
DEFAULT_BASELINE = "/绝对路径/baseline.md"
DEFAULT_OUTPUT_DIR = "/绝对路径/debug_out"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="启动 trend_prompt_lab，并转发常用参数。",
    )
    parser.add_argument("game_essential", nargs="?", default=DEFAULT_GAME_ESSENTIAL)
    parser.add_argument("baseline", nargs="?", default=DEFAULT_BASELINE)
    parser.add_argument("output_dir", nargs="?", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--template", help="可选模板名，如 default/wcba/ncaa")
    parser.add_argument("--prompts-dir", help="可选自定义 prompts 目录")
    parser.add_argument("--agent-prompt", help="可选自定义 agent prompt 文件")
    parser.add_argument("--adapter-prompt", help="可选自定义 adapter prompt 文件")
    parser.add_argument("--runtime-prompt", help="可选自定义 runtime prompt 文件")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    cmd = [
        sys.executable,
        str(RUNNER_PATH),
        "--game-essential",
        args.game_essential,
        "--baseline",
        args.baseline,
        "--output-dir",
        args.output_dir,
    ]
    if args.template:
        cmd.extend(["--template", args.template])
    if args.prompts_dir:
        cmd.extend(["--prompts-dir", args.prompts_dir])
    if args.agent_prompt:
        cmd.extend(["--agent-prompt", args.agent_prompt])
    if args.adapter_prompt:
        cmd.extend(["--adapter-prompt", args.adapter_prompt])
    if args.runtime_prompt:
        cmd.extend(["--runtime-prompt", args.runtime_prompt])

    try:
        subprocess.run(cmd, cwd=PROJECT_DIR, check=True)
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
