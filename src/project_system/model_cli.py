"""Small smoke-test command for the configured local or hosted chat model."""
from __future__ import annotations

import argparse
import os
import sys

from .llm import OpenAICompatibleChatModel


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="project-system-model-test",
        description="Send one smoke-test prompt to the configured chat model.",
    )
    parser.add_argument(
        "--prompt",
        default="Reply with exactly: local model connection successful.",
        help="Prompt to send (default: a short connection check).",
    )
    parser.add_argument(
        "--system",
        default="You are a helpful assistant. Answer the user's request directly.",
        help="System instruction for this one test request.",
    )
    args = parser.parse_args(argv)

    model_name = os.environ.get("PROJECT_SYSTEM_MODEL")
    if not model_name:
        parser.error("Set PROJECT_SYSTEM_MODEL to the installed model name.")

    endpoint = os.environ.get(
        "PROJECT_SYSTEM_ENDPOINT", "http://localhost:11434/v1"
    )
    api_key_env = os.environ.get("PROJECT_SYSTEM_API_KEY_ENV") or None

    model = OpenAICompatibleChatModel(
        model=model_name,
        endpoint=endpoint,
        api_key_env=api_key_env,
    )
    try:
        print(model.generate(system=args.system, prompt=args.prompt))
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Model request failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
