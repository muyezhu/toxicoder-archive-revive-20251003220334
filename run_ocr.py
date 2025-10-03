import subprocess
import os
from typing import Optional

def perform_ocr(input_path: str, output_alto_path: str, psm: int = 3) -> bool:
    """
    Executes Tesseract OCR on a preprocessed image to generate a structured ALTO XML file.

    Args:
        input_path: Path to the cleaned image.
        output_alto_path: Path where the generated alto.xml should be saved.
        psm: Page Segmentation Mode for Tesseract.

    Returns:
        True if OCR was successful, False otherwise.
    """
    output_basename = os.path.splitext(output_alto_path)[0]
    
    command = [
        "tesseract",
        input_path,
        output_basename,
        "--psm",
        str(psm),
        "alto"
    ]
    
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        
        # Tesseract automatically adds .xml, so we rename it
        os.rename(f"{output_basename}.xml", output_alto_path)
        
        return True
    except FileNotFoundError:
        print("Error: Tesseract is not installed or not in your PATH.")
        return False
    except subprocess.CalledProcessError as e:
        print(f"Error during Tesseract execution: {e}")
        print(f"Stderr: {e.stderr}")
        return False
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return False

if __name__ == "__main__":
    # Create a dummy image file for testing
    try:
        from PIL import Image
        dummy_image = Image.new('RGB', (100, 30), color = 'red')
        dummy_image.save("dummy_image.png")
    except ImportError:
        print("Pillow is not installed. Please install it using: pip install Pillow")
        exit(1)


    if perform_ocr("dummy_image.png", "output.xml"):
        print("OCR performed successfully. Output saved to output.xml")
    else:
        print("OCR failed.")