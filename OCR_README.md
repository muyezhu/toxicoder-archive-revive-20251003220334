# OCR and Layout Analysis Script

## Overview
The `run_ocr.py` script provides a robust interface for executing Tesseract OCR on preprocessed images to generate structured ALTO XML files. It uses Tesseract 5's command-line interface via Python's subprocess module for maximum compatibility and control.

## Features
- **ALTO XML Generation**: Generates structured ALTO (Analyzed Layout and Text Object) XML files containing OCR results and layout data.
- **Configurable PSM**: Supports all Tesseract Page Segmentation Modes (0-13) via a command-line argument.
- **Error Handling**: Comprehensive error checking and logging.
- **CLI Interface**: A simple and effective command-line interface for easy integration into scripts and workflows.

## Installation

### Prerequisites
1. Python 3.7+
2. Tesseract OCR 5.x

### Install Tesseract
Follow the official installation instructions for your operating system.

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Verify installation:**
```bash
tesseract --version
```

### Install Python Dependencies
The test suite requires the `Pillow` library. Install it using pip:
```bash
pip install -r requirements.txt
```

## Usage

### As a Python Module
The `perform_ocr` function can be imported and used in other Python scripts.

```python
from run_ocr import perform_ocr

# Basic usage with default PSM (3)
success = perform_ocr(
    input_path="path/to/cleaned_image.png",
    output_alto_path="path/to/output.xml"
)

# With a custom PSM
success = perform_ocr(
    input_path="path/to/cleaned_image.png",
    output_alto_path="path/to/output.xml",
    psm=4  # Assume a single column of text
)
```

### Command-Line Interface
The script can be run directly from the command line.

**Basic usage:**
```bash
python3 run_ocr.py input_image.png output_alto.xml
```

**With a custom PSM:**
```bash
python3 run_ocr.py input_image.png output_alto.xml --psm 4
```

**With verbose logging for debugging:**
```bash
python3 run_ocr.py input_image.png output_alto.xml --verbose
```

**Get help:**
```bash
python3 run_ocr.py --help
```

## Page Segmentation Modes (PSM)
The `--psm` flag allows you to specify the Page Segmentation Mode. This is a critical setting for achieving high accuracy.

| PSM | Description                                                 |
|-----|-------------------------------------------------------------|
| 0   | Orientation and script detection (OSD) only                 |
| 1   | Automatic page segmentation with OSD                        |
| 2   | Automatic page segmentation, but no OSD, or OCR             |
| 3   | **Fully automatic page segmentation, but no OSD (Default)** |
| 4   | Assume a single column of text of variable sizes            |
| 5   | Assume a single uniform block of vertically aligned text    |
| 6   | Assume a single uniform block of text                       |
| 7   | Treat the image as a single text line                       |
| 8   | Treat the image as a single word                            |
| 9   | Treat the image as a single word in a circle                |
| 10  | Treat the image as a single character                       |
| 11  | Sparse text. Find as much text as possible                  |
| 12  | Sparse text with OSD                                        |
| 13  | Raw line. Treat the image as a single text line             |

## Testing
The repository includes a suite of unit tests to ensure the reliability of the OCR script.

To run the tests, first install the test dependencies:
```bash
pip install pytest
```

Then, run the test suite from the root of the repository:
```bash
pytest tests/test_run_ocr.py
```

The tests use `unittest.mock` to simulate Tesseract's behavior, allowing for fast and reliable testing without requiring an actual Tesseract installation during the test run.