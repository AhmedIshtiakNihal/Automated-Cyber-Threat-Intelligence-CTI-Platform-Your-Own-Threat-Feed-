"""Digest entrypoint."""

import argparse
from pathlib import Path

from src.intelligence_digest.report_generator import ReportGenerator
from src.utils import setup_logging


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["pdf", "html"], default="pdf")
    parser.add_argument("--output", default="output")
    args = parser.parse_args()

    logger = setup_logging("digest.main")
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    generator = ReportGenerator()

    if args.format == "pdf":
        output_path = output_dir / "digest.pdf"
        generator.generate_pdf(output_path)
        logger.info("PDF digest generated at %s", output_path)
    else:
        output_path = output_dir / "digest.html"
        generator.generate_html(output_path)
        logger.info("HTML digest generated at %s", output_path)


if __name__ == "__main__":
    main()
