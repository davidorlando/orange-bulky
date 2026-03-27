import argparse
import os
import sys

import anthropic
import pydantic

from exceptions import ConfigurationError, GenerationError
from generator import generate_deck
from slide_builder import build_presentation


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="slidegen",
        description="Generate a PowerPoint slide deck using Claude AI.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--topic", help="Topic for the slide deck")
    group.add_argument("--text", metavar="FILE", help="Path to a source text file")
    parser.add_argument("--slides", type=int, default=8,
                        help="Number of slides to generate (3-30, default: 8)")
    parser.add_argument("--template", metavar="FILE",
                        help="Path to a .pptx template file (optional)")
    parser.add_argument("--output", default="output.pptx",
                        help="Output file path (default: output.pptx)")
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if not args.topic and not args.text:
        raise ConfigurationError("Provide either --topic or --text (path to a text file).")
    if not (3 <= args.slides <= 30):
        raise ConfigurationError("--slides must be between 3 and 30.")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise ConfigurationError("ANTHROPIC_API_KEY environment variable is not set.")
    if args.template and not os.path.isfile(args.template):
        raise ConfigurationError(f"Template file not found: {args.template}")
    output_dir = os.path.dirname(os.path.abspath(args.output))
    if not os.path.isdir(output_dir):
        raise ConfigurationError(f"Output directory does not exist: {output_dir}")


def main() -> int:
    args = parse_args()

    try:
        validate_args(args)
    except ConfigurationError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    source_text: str | None = None
    if args.text:
        try:
            with open(args.text) as f:
                source_text = f.read()
        except OSError as e:
            print(f"Error reading text file: {e}", file=sys.stderr)
            return 1

    label = f'"{args.topic}"' if args.topic else args.text
    print(f"Generating {args.slides}-slide deck for {label}...")

    try:
        deck = generate_deck(
            topic=args.topic or "",
            num_slides=args.slides,
            source_text=source_text,
        )
    except anthropic.AuthenticationError:
        print("Error: Invalid ANTHROPIC_API_KEY.", file=sys.stderr)
        return 1
    except anthropic.RateLimitError:
        print("Error: API rate limit reached. Try again shortly.", file=sys.stderr)
        return 1
    except anthropic.APIConnectionError:
        print("Error: Cannot connect to Anthropic API. Check your network.", file=sys.stderr)
        return 1
    except anthropic.APIStatusError as e:
        print(f"Error: Anthropic API returned status {e.status_code}: {e.message}", file=sys.stderr)
        return 1
    except pydantic.ValidationError as e:
        print(f"Error: Claude returned unexpected structure:\n{e}", file=sys.stderr)
        return 1
    except GenerationError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if len(deck.slides) != args.slides:
        print(f"Note: requested {args.slides} slides, got {len(deck.slides)}.")

    print(f"Rendering {len(deck.slides)} slides...")

    try:
        build_presentation(deck, args.output, template_path=args.template)
    except Exception as e:
        print(f"Error rendering presentation: {e}", file=sys.stderr)
        return 1

    print(f"Done. Saved to: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
