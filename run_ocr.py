"""Utility for running Tesseract OCR and producing ALTO XML output."""
from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

# Default Page Segmentation Mode (PSM) for Tesseract. This can be overridden by
# setting the environment variable ``TESSERACT_PSM`` before invoking the script.
DEFAULT_PSM = os.environ.get("TESSERACT_PSM", "3")


def perform_ocr(input_path: str, output_alto_path: str) -> bool:
    """Run Tesseract OCR on ``input_path`` and write ALTO XML to ``output_alto_path``.

    Parameters
    ----------
    input_path:
        Path to the cleaned/preprocessed image that should be passed to
        Tesseract.
    output_alto_path:
        Destination path for the resulting ALTO XML file.

    Returns
    -------
    bool
        ``True`` if Tesseract completed successfully and the output file was
        produced, otherwise ``False``.
    """

    input_image = Path(input_path)
    if not input_image.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")

    output_path = Path(output_alto_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Tesseract expects the output argument without a suffix because it appends
    # the correct extension automatically.
    if output_path.suffix:
        output_basename = output_path.with_suffix("")
    else:
        output_basename = output_path

    psm_value = os.environ.get("TESSERACT_PSM", DEFAULT_PSM)

    command = [
        "tesseract",
        str(input_image),
        str(output_basename),
        "alto",
        "-psm",
        str(psm_value),
    ]

    logging.debug("Executing Tesseract command: %s", " ".join(command))

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        logging.error("Tesseract OCR failed: %s", result.stderr.strip())
        return False

    generated_output = output_basename.with_suffix(".xml")
    if not generated_output.exists():
        logging.error("Expected ALTO XML output not found at %s", generated_output)
        return False

    try:
        generated_output.replace(output_path)
    except OSError as exc:
        logging.error("Failed to move ALTO XML to destination: %s", exc)
        return False

    logging.info("ALTO XML generated at %s", output_path)
    return True
