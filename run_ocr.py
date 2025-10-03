#!/usr/bin/env python3
"""
OCR and Layout Analysis Script using Tesseract 5
Generates structured ALTO XML files from preprocessed images.
"""

import os
import subprocess
import logging
import shutil
from typing import Optional
from pathlib import Path


def perform_ocr(
    input_path: str, 
    output_alto_path: str, 
    psm: Optional[int] = 3
) -> bool:
    """
    Execute Tesseract OCR on a preprocessed image to generate a structured ALTO XML file.
    
    Args:
        input_path: Path to the cleaned image from preprocessing.
        output_alto_path: Path where the generated alto.xml should be saved.
        psm: Page Segmentation Mode for Tesseract (default: 3).
             Common PSM values:
             0 = Orientation and script detection (OSD) only.
             1 = Automatic page segmentation with OSD.
             2 = Automatic page segmentation, but no OSD, or OCR.
             3 = Fully automatic page segmentation, but no OSD. (Default)
             4 = Assume a single column of text of variable sizes.
             5 = Assume a single uniform block of vertically aligned text.
             6 = Assume a single uniform block of text.
             7 = Treat the image as a single text line.
             8 = Treat the image as a single word.
             9 = Treat the image as a single word in a circle.
             10 = Treat the image as a single character.
             11 = Sparse text. Find as much text as possible in no particular order.
             12 = Sparse text with OSD.
             13 = Raw line. Treat the image as a single text line,
                  bypassing hacks that are Tesseract-specific.
    
    Returns:
        bool: True if OCR was successful, False otherwise.
    """
    # Setup logging if not already configured
    if not logging.getLogger().hasHandlers():
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
    
    logger = logging.getLogger(__name__)
    
    # Validate input file exists
    if not os.path.exists(input_path):
        logger.error(f"Input file does not exist: {input_path}")
        return False
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_alto_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"Created output directory: {output_dir}")
    
    # Prepare the output basename (without extension) for Tesseract
    # Tesseract will automatically append .xml to this
    output_basename = os.path.splitext(output_alto_path)[0]
    
    # Construct the Tesseract command
    # Format: tesseract [input_path] [output_basename] alto -psm [psm_value]
    tesseract_cmd = [
        'tesseract',
        input_path,
        output_basename,
        'alto',
        f'--psm={psm}'
    ]
    
    logger.info(f"Running Tesseract OCR on: {input_path}")
    logger.info(f"Tesseract command: {' '.join(tesseract_cmd)}")
    logger.info(f"Page Segmentation Mode (PSM): {psm}")
    
    try:
        # Execute Tesseract command
        result = subprocess.run(
            tesseract_cmd,
            capture_output=True,
            text=True,
            check=False  # We'll check the return code manually
        )
        
        # Check return code
        if result.returncode != 0:
            logger.error(f"Tesseract failed with return code: {result.returncode}")
            logger.error(f"Tesseract stderr: {result.stderr}")
            return False
        
        # Tesseract automatically creates output_basename.xml
        tesseract_output = f"{output_basename}.xml"
        
        # Check if the output file was created
        if not os.path.exists(tesseract_output):
            logger.error(f"Tesseract did not create expected output file: {tesseract_output}")
            return False
        
        # If the desired output path is different from what Tesseract created,
        # rename/move the file
        if tesseract_output != output_alto_path:
            # Ensure we don't overwrite without warning
            if os.path.exists(output_alto_path):
                logger.warning(f"Output file already exists, overwriting: {output_alto_path}")
                os.remove(output_alto_path)
            
            shutil.move(tesseract_output, output_alto_path)
            logger.info(f"Renamed output from {tesseract_output} to {output_alto_path}")
        
        # Verify the final output file exists and has content
        if os.path.exists(output_alto_path) and os.path.getsize(output_alto_path) > 0:
            logger.info(f"Successfully generated ALTO XML: {output_alto_path}")
            logger.info(f"Output file size: {os.path.getsize(output_alto_path)} bytes")
            return True
        else:
            logger.error(f"Output file is missing or empty: {output_alto_path}")
            return False
            
    except FileNotFoundError:
        logger.error("Tesseract is not installed or not in PATH")
        logger.error("Please install Tesseract: sudo apt-get install tesseract-ocr")
        return False
    except subprocess.SubprocessError as e:
        logger.error(f"Subprocess error during OCR: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during OCR processing: {e}")
        return False


def perform_ocr_batch(
    input_paths: list,
    output_dir: str,
    psm: Optional[int] = 3,
    preserve_structure: bool = True
) -> dict:
    """
    Perform OCR on multiple images in batch.
    
    Args:
        input_paths: List of paths to cleaned images.
        output_dir: Directory where ALTO XML files should be saved.
        psm: Page Segmentation Mode for Tesseract (default: 3).
        preserve_structure: If True, maintain directory structure in output.
    
    Returns:
        dict: Dictionary mapping input paths to output paths (or None if failed).
    """
    results = {}
    
    for input_path in input_paths:
        # Generate output filename
        base_name = Path(input_path).stem
        
        if preserve_structure:
            # Maintain relative directory structure
            rel_path = os.path.relpath(os.path.dirname(input_path))
            output_subdir = os.path.join(output_dir, rel_path)
            os.makedirs(output_subdir, exist_ok=True)
            output_alto_path = os.path.join(output_subdir, f"{base_name}_alto.xml")
        else:
            # Flat structure
            output_alto_path = os.path.join(output_dir, f"{base_name}_alto.xml")
        
        # Perform OCR
        success = perform_ocr(input_path, output_alto_path, psm)
        results[input_path] = output_alto_path if success else None
    
    return results


def main():
    """
    Command-line interface for the OCR script.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Execute Tesseract OCR to generate ALTO XML files"
    )
    parser.add_argument(
        "input_path",
        help="Path to the cleaned/preprocessed image"
    )
    parser.add_argument(
        "output_alto_path",
        help="Path where the generated ALTO XML should be saved"
    )
    parser.add_argument(
        "--psm",
        type=int,
        default=3,
        choices=range(14),
        help="Page Segmentation Mode (0-13, default: 3)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Perform OCR
    success = perform_ocr(
        args.input_path,
        args.output_alto_path,
        args.psm
    )
    
    # Exit with appropriate code
    exit(0 if success else 1)


if __name__ == "__main__":
    main()