"""List Google AI Studio models supporting generateContent."""

from __future__ import annotations

import os
import sys

from google import genai


def main() -> None:
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        print("GOOGLE_API_KEY is not set. Export it in your shell and re-run.", file=sys.stderr)
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    for m in client.models.list():
        actions = getattr(m, "supported_actions", None) or []
        if "generateContent" in actions or not actions:
            print(m.name)


if __name__ == "__main__":
    main()
