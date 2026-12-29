from __future__ import annotations

import argparse
import json
import sys

from portrait_to_sheet.core.config import AppConfig
from portrait_to_sheet.core.logger import get_logger
from portrait_to_sheet.pipeline.generation_stage import generate_assets
from portrait_to_sheet.pipeline.orchestrator import run_pipeline
from portrait_to_sheet.pipeline.reverse_stage import reverse_image
from portrait_to_sheet.pipeline.turnaround_stage import build_turnaround


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="portrait-to-sheet", description="Local portrait-to-turnaround asset pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    reverse = sub.add_parser("reverse", help="Reverse image into structured prompts")
    reverse.add_argument("--input", required=True, help="Input image path")
    reverse.add_argument("--character-id", help="Character identifier")

    turnaround = sub.add_parser("turnaround", help="Build three-view prompts")
    turnaround.add_argument("--input", required=True, help="Reverse result JSON path")
    turnaround.add_argument("--character-id", help="Character identifier")

    generate = sub.add_parser("generate", help="Generate placeholder assets")
    generate.add_argument("--input", required=True, help="Turnaround prompt JSON path")
    generate.add_argument("--character-id", help="Character identifier")

    pipeline = sub.add_parser("pipeline", help="Run reverse, turnaround, and generation")
    pipeline.add_argument("--input", required=True, help="Input image path")
    pipeline.add_argument("--character-id", help="Character identifier")

    check = sub.add_parser("check", help="Check local environment")
    check.add_argument("--config", help="Optional YAML config path")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = get_logger()
    config = AppConfig.load(getattr(args, "config", None))

    if args.command == "check":
        logger.info("Python: %s", sys.executable)
        logger.info("Ollama host: %s", config.ollama_host)
        logger.info("VLM model: %s", config.vlm_model)
        logger.info("Text model: %s", config.text_model)
        return 0

    if args.command == "reverse":
        result = reverse_image(config, args.input, args.character_id)
    elif args.command == "turnaround":
        result = build_turnaround(config, args.input, args.character_id)
    elif args.command == "generate":
        result = generate_assets(config, args.input, args.character_id)
    elif args.command == "pipeline":
        result = run_pipeline(config, args.input, args.character_id)
    else:
        parser.print_help()
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
