import argparse
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Union

# Set up a logger for the module
logger = logging.getLogger(__name__)

def perform_ocr(input_path: Union[str, Path], output_alto_path: Union[str, Path], psm: int = 3) -> bool:
    """
    Executes Tesseract OCR on a preprocessed image to generate a structured ALTO XML file.

    Args:
        input_path: Path to the cleaned image.
        output_alto_path: Path where the generated alto.xml should be saved.
        psm: Page Segmentation Mode for Tesseract (0-13, default: 3).

    Returns:
        True if OCR was successful, False otherwise.
    """
    input_p = Path(input_path)
    output_p = Path(output_alto_path)

    # Validate input file exists
    if not input_p.is_file():
        logger.error(f"Input file not found: {input_p}")
        return False

    # Ensure output directory exists
    output_p.parent.mkdir(parents=True, exist_ok=True)

    # Tesseract expects the output path without the extension.
    # It will add .xml automatically.
    output_basename = output_p.with_suffix('')
    tesseract_output_path = output_basename.with_suffix('.xml')

    command = [
        "tesseract",
        str(input_p),
        str(output_basename),
        "-psm",
        str(psm),
        "alto",
    ]

    logger.info(f"Executing Tesseract command: {' '.join(command)}")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False  # We check the return code manually
        )

        if result.returncode != 0:
            logger.error(f"Tesseract OCR failed with return code {result.returncode}")
            logger.error(f"Stderr: {result.stderr.strip()}")
            # Clean up potentially created (but empty) file by Tesseract
            if tesseract_output_path.exists():
                tesseract_output_path.unlink()
            return False

        if not tesseract_output_path.is_file():
            logger.error(f"Tesseract did not create the expected output file: {tesseract_output_path}")
            logger.error(f"Stderr: {result.stderr.strip()}")
            return False

        # Only move the file if the destination is different from what Tesseract created.
        if tesseract_output_path != output_p:
            shutil.move(str(tesseract_output_path), str(output_p))

        logger.info(f"Successfully generated ALTO XML at {output_p}")
        return True

    except FileNotFoundError:
        logger.error("Tesseract executable not found. Please ensure Tesseract is installed and in your PATH.")
        return False
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        return False

def main():
    """Command-line interface for the OCR script."""
    parser = argparse.ArgumentParser(
        description="Execute Tesseract OCR to generate an ALTO XML file."
    )
    parser.add_argument("input_path", help="Path to the input image file.")
    parser.add_argument("output_alto_path", help="Path to save the generated ALTO XML file.")
    parser.add_argument(
        "--psm",
        type=int,
        default=3,
        choices=range(14),
        metavar="[0-13]",
        help="Tesseract Page Segmentation Mode (default: 3).",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose logging."
    )

    args = parser.parse_args()

    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        stream=sys.stdout,
    )

    success = perform_ocr(args.input_path, args.output_alto_path, args.psm)

    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()