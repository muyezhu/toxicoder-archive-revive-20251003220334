import logging
import os
import cv2
from lxml import etree
from typing import Optional


def create_html_from_alto(alto_path: str, output_html_path: str, image_dir_path: str, original_scan_path: str) -> bool:
    """
    Parse an ALTO XML file and generate an HTML file that visually reconstructs the original page layout.
    
    Args:
        alto_path: Path to the alto.xml file
        output_html_path: Path where the final .html file should be saved
        image_dir_path: Path to the directory where extracted images should be saved
        original_scan_path: Path to the original scanned image for image extraction
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        logging.info(f"Generating HTML from ALTO: {alto_path}")
        
        # Ensure image directory exists
        os.makedirs(image_dir_path, exist_ok=True)
        
        # Parse ALTO XML file
        tree = etree.parse(alto_path)
        root = tree.getroot()
        
        # Define namespace for ALTO
        ns = {'alto': 'http://www.loc.gov/standards/alto/ns-v4#'}
        
        # Create HTML document structure
        html_content = _create_html_structure()
        
        # Process String elements
        string_elements = root.xpath('//alto:String', namespaces=ns)
        logging.info(f"Found {len(string_elements)} String elements")
        
        for string_elem in string_elements:
            span_html = _create_string_span(string_elem)
            html_content += span_html
        
        # Process Illustration elements
        illustration_elements = root.xpath('//alto:Illustration', namespaces=ns)
        logging.info(f"Found {len(illustration_elements)} Illustration elements")
        
        for i, illus_elem in enumerate(illustration_elements):
            img_html = _extract_and_create_image(illus_elem, original_scan_path, image_dir_path, output_html_path, i)
            if img_html:
                html_content += img_html
        
        # Add fixed-position button for original scan
        html_content += _create_original_scan_button(original_scan_path)
        
        # Close HTML structure
        html_content += "</body>\n</html>"
        
        # Write HTML file
        with open(output_html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logging.info(f"HTML file successfully created: {output_html_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error generating HTML from ALTO: {str(e)}")
        return False


def _create_html_structure() -> str:
    """Create the basic HTML document structure with CSS link."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ALTO XML Reconstruction</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
"""


def _create_string_span(string_elem) -> str:
    """Create a positioned span element from a String element."""
    try:
        content = string_elem.get('CONTENT', '')
        hpos = string_elem.get('HPOS', '0')
        vpos = string_elem.get('VPOS', '0')
        width = string_elem.get('WIDTH', '0')
        height = string_elem.get('HEIGHT', '0')
        
        # Escape HTML content
        content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        span_html = f'<span style="position: absolute; left: {hpos}px; top: {vpos}px; width: {width}px; height: {height}px;">{content}</span>\n'
        return span_html
        
    except Exception as e:
        logging.warning(f"Error processing String element: {str(e)}")
        return ""


def _extract_and_create_image(illus_elem, original_scan_path: str, image_dir_path: str, output_html_path: str, index: int) -> Optional[str]:
    """Extract image region and create img tag."""
    try:
        # Get coordinates from Illustration element
        hpos = int(float(illus_elem.get('HPOS', '0')))
        vpos = int(float(illus_elem.get('VPOS', '0')))
        width = int(float(illus_elem.get('WIDTH', '0')))
        height = int(float(illus_elem.get('HEIGHT', '0')))
        
        if width <= 0 or height <= 0:
            logging.warning(f"Invalid dimensions for illustration {index}: {width}x{height}")
            return None
        
        # Load original image
        original_img = cv2.imread(original_scan_path)
        if original_img is None:
            logging.error(f"Could not load original scan: {original_scan_path}")
            return None
        
        # Ensure coordinates are within image bounds
        img_height, img_width = original_img.shape[:2]
        hpos = max(0, min(hpos, img_width - width))
        vpos = max(0, min(vpos, img_height - height))
        width = min(width, img_width - hpos)
        height = min(height, img_height - vpos)
        
        # Crop the image region
        cropped_img = original_img[vpos:vpos+height, hpos:hpos+width]
        
        # Save cropped image
        image_filename = f"illustration_{index}.png"
        image_path = os.path.join(image_dir_path, image_filename)
        cv2.imwrite(image_path, cropped_img)
        
        # Create img tag
        img_html = f'<img src="{os.path.relpath(image_path, os.path.dirname(output_html_path))}" style="position: absolute; left: {hpos}px; top: {vpos}px; width: {width}px; height: {height}px;" alt="Illustration {index}">\n'
        
        logging.info(f"Extracted illustration {index} to: {image_path}")
        return img_html
        
    except Exception as e:
        logging.error(f"Error extracting illustration {index}: {str(e)}")
        return None


def _create_original_scan_button(original_scan_path: str) -> str:
    """Create a fixed-position button linking to the original scan."""
    return f"""<div class="original-scan-button">
    <a href="{original_scan_path}" target="_blank" class="scan-link">
        View Original Scan
    </a>
</div>
"""


def generate_html(alto_path, output_dir):
    """
    Legacy function for backward compatibility.
    Generates an HTML file from ALTO XML to visualize the document structure.
    """
    logging.info(f"Generating HTML from: {alto_path}")

    # Construct the output path
    base_name = os.path.splitext(os.path.basename(alto_path))[0]
    html_path = os.path.join(output_dir, f"{base_name}.html")
    
    # Create image directory
    image_dir = os.path.join(output_dir, f"{base_name}_images")
    
    # For this legacy function, we'll need a default original scan path
    # This should be provided by the caller in a real implementation
    original_scan_path = "original_scan.png"  # Default placeholder
    
    success = create_html_from_alto(alto_path, html_path, image_dir, original_scan_path)
    
    if success:
        logging.info(f"HTML file saved to: {html_path}")
        return html_path
    else:
        logging.error("Failed to generate HTML file")
        return None
