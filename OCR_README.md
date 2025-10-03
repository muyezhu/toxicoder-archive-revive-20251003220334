# OCR and Layout Analysis Script

## Overview
The `run_ocr.py` script provides a robust interface for executing Tesseract OCR on preprocessed images to generate structured ALTO XML files. It uses Tesseract 5's command-line interface via Python's subprocess module for maximum compatibility and control.

## Features
- **ALTO XML Generation**: Generates structured ALTO (Analyzed Layout and Text Object) XML files containing OCR results and layout data
- **Configurable PSM**: Supports all Tesseract Page Segmentation Modes (0-13)
- **Error Handling**: Comprehensive error checking and logging
- **Batch Processing**: Support for processing multiple images
- **CLI Interface**: Command-line interface for easy integration

## Installation

### Prerequisites
1. Python 3.6 or higher
2. Tesseract OCR 5.x

### Install Tesseract
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Verify installation
tesseract --version
```

## Usage

### As a Python Module

```python
from run_ocr import perform_ocr

# Basic usage with default PSM (3)
success = perform_ocr(
    input_path="path/to/cleaned_image.png",
    output_alto_path="path/to/output.xml"
)

# With custom PSM
success = perform_ocr(
    input_path="path/to/cleaned_image.png",
    output_alto_path="path/to/output.xml",
    psm=4  # Single column of text
)

# Batch processing
from run_ocr import perform_ocr_batch

results = perform_ocr_batch(
    input_paths=["image1.png", "image2.png"],
    output_dir="output/",
    psm=3,
    preserve_structure=True
)
```

### Command-Line Interface

```bash
# Basic usage
python3 run_ocr.py input_image.png output_alto.xml

# With custom PSM
python3 run_ocr.py input_image.png output_alto.xml --psm 4

# With verbose logging
python3 run_ocr.py input_image.png output_alto.xml --verbose

# Help
python3 run_ocr.py --help
```

## Page Segmentation Modes (PSM)

| PSM | Description |
|-----|-------------|
| 0   | Orientation and script detection (OSD) only |
| 1   | Automatic page segmentation with OSD |
| 2   | Automatic page segmentation, but no OSD, or OCR |
| 3   | **Fully automatic page segmentation, but no OSD (Default)** |
| 4   | Assume a single column of text of variable sizes |
| 5   | Assume a single uniform block of vertically aligned text |
| 6   | Assume a single uniform block of text |
| 7   | Treat the image as a single text line |
| 8   | Treat the image as a single word |
| 9   | Treat the image as a single word in a circle |
| 10  | Treat the image as a single character |
| 11  | Sparse text. Find as much text as possible in no particular order |
| 12  | Sparse text with OSD |
| 13  | Raw line. Treat the image as a single text line, bypassing hacks |

## Function Signature

```python
def perform_ocr(
    input_path: str, 
    output_alto_path: str, 
    psm: Optional[int] = 3
) -> bool:
```

### Parameters
- **input_path** (str): Path to the cleaned/preprocessed image
- **output_alto_path** (str): Path where the generated ALTO XML should be saved
- **psm** (int, optional): Page Segmentation Mode (0-13, default: 3)

### Returns
- **bool**: True if OCR was successful, False otherwise

## Output Format

The script generates ALTO XML files conforming to the ALTO (Analyzed Layout and Text Object) standard. ALTO XML includes:
- Document structure and layout information
- Text content with coordinates
- Word and character-level bounding boxes
- Reading order information
- OCR confidence scores

Example ALTO XML structure:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<alto xmlns="http://www.loc.gov/standards/alto/ns-v3#">
    <Description>
        <MeasurementUnit>pixel</MeasurementUnit>
        <sourceImageInformation>
            <fileName>input_image.png</fileName>
        </sourceImageInformation>
        <OCRProcessing>
            <processingSoftware>
                <softwareName>tesseract 5.5.0</softwareName>
            </processingSoftware>
        </OCRProcessing>
    </Description>
    <Layout>
        <Page>
            <PrintSpace>
                <TextBlock>
                    <TextLine>
                        <String CONTENT="Example" HPOS="10" VPOS="20" WIDTH="100" HEIGHT="15"/>
                    </TextLine>
                </TextBlock>
            </PrintSpace>
        </Page>
    </Layout>
</alto>
```

## Error Handling

The script includes comprehensive error handling for:
- Missing input files
- Tesseract not installed or not in PATH
- Failed OCR processing
- Invalid PSM values
- File system permissions issues

All errors are logged with detailed messages to help with troubleshooting.

## Testing

Run the test suite:
```bash
# Unit tests
python3 tests/test_run_ocr.py

# Integration test with actual images
python3 tests/test_run_ocr.py --integration

# Verbose output
python3 tests/test_run_ocr.py --verbose
```

## Integration with Pipeline

The OCR script integrates seamlessly with the document processing pipeline:

1. **Preprocessing**: Images are cleaned and enhanced
2. **OCR**: This script processes the cleaned images
3. **RAG Normalization**: ALTO XML is normalized for retrieval
4. **HTML Generation**: ALTO XML is converted to HTML for display

## Performance Considerations

- PSM selection significantly affects OCR accuracy
- Use PSM 3 (default) for general documents
- Use PSM 4 for single-column text
- Use PSM 11 for sparse text or mixed layouts
- Processing time depends on image size and complexity

## Troubleshooting

### Tesseract Not Found
```bash
# Check if Tesseract is installed
which tesseract

# Install if missing
sudo apt-get install tesseract-ocr
```

### Poor OCR Results
- Ensure input images are properly preprocessed
- Try different PSM values
- Check image resolution (300 DPI recommended)
- Verify image is not skewed or rotated

### Empty or Invalid XML
- Check Tesseract version (5.x required)
- Verify input image is readable
- Check file permissions
- Review error logs for details

## License
This script is part of the Archive Revive project and follows the project's licensing terms.