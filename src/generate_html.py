import logging
import os
import cv2
from lxml import etree

def create_html_from_alto(alto_path: str, output_html_path: str, image_dir_path: str, original_scan_path: str) -> bool:
    """
    Parses an ALTO XML file and generates an HTML file that visually reconstructs the original page layout.

    Args:
        alto_path (str): Path to the alto.xml file.
        output_html_path (str): Path where the final .html file should be saved.
        image_dir_path (str): Path to the directory where extracted images should be saved.
        original_scan_path (str): Path to the original scanned image for image extraction.

    Returns:
        bool: True if HTML generation is successful, False otherwise.
    """
    logging.info(f"Creating HTML from ALTO file: {alto_path}")
    try:
        # Create output directory for images if it doesn't exist
        os.makedirs(image_dir_path, exist_ok=True)

        # Parse the ALTO XML file
        try:
            tree = etree.parse(alto_path)
        except etree.XMLSyntaxError as e:
            logging.error(f"Failed to parse ALTO XML file: {alto_path}. Error: {e}")
            return False

        # Get the namespace from the root element
        ns = tree.getroot().nsmap
        # The default namespace has a key of None, but lxml requires a prefix for XPath.
        # Let's assign 'alto' as the prefix for the default namespace.
        if None in ns:
            ns['alto'] = ns.pop(None)

        # Basic HTML structure
        html_tag = etree.Element("html")
        head = etree.SubElement(html_tag, "head")
        etree.SubElement(head, "title").text = f"ALTO Output - {os.path.basename(alto_path)}"
        
        # Create style.css in the same directory as the HTML file
        style_css_path = os.path.join(os.path.dirname(output_html_path), "style.css")
        if not os.path.exists(style_css_path):
            with open(style_css_path, "w") as f:
                f.write("body { margin: 0; }") # Simple style

        etree.SubElement(head, "link", rel="stylesheet", href="style.css")
        body = etree.SubElement(html_tag, "body")

        # Load the original scan image
        original_image = cv2.imread(original_scan_path)
        if original_image is None:
            logging.error(f"Failed to load original scan image: {original_scan_path}")
            return False
            
        page_height = int(float(tree.xpath("//alto:Page", namespaces=ns)[0].get("HEIGHT")))
        page_width = int(float(tree.xpath("//alto:Page", namespaces=ns)[0].get("WIDTH")))

        body.set("style", f"position: relative; height: {page_height}px; width: {page_width}px;")

        # Process String elements
        for string_element in tree.xpath("//alto:String", namespaces=ns):
            content = string_element.get("CONTENT")
            hpos = string_element.get("HPOS")
            vpos = string_element.get("VPOS")
            width = string_element.get("WIDTH")
            height = string_element.get("HEIGHT")

            if any(v is None for v in [hpos, vpos, width, height]):
                logging.warning(f"Skipping a <String> element due to missing coordinate attributes.")
                continue

            span = etree.SubElement(body, "span")
            span.text = content
            span.set("style", f"position: absolute; left: {hpos}px; top: {vpos}px; width: {width}px; height: {height}px;")

        # Process Illustration elements
        for idx, illust_element in enumerate(tree.xpath("//alto:Illustration", namespaces=ns)):
            hpos = illust_element.get("HPOS")
            vpos = illust_element.get("VPOS")
            width = illust_element.get("WIDTH")
            height = illust_element.get("HEIGHT")

            if any(v is None for v in [hpos, vpos, width, height]):
                logging.warning(f"Skipping an <Illustration> element due to missing coordinate attributes.")
                continue
                
            hpos, vpos, width, height = int(float(hpos)), int(float(vpos)), int(float(width)), int(float(height))

            # Crop the image
            cropped_image = original_image[vpos:vpos+height, hpos:hpos+width]
            
            # Save the cropped image
            image_filename = f"illustration_{idx}.png"
            image_path = os.path.join(image_dir_path, image_filename)
            if not cv2.imwrite(image_path, cropped_image):
                logging.error(f"Failed to write cropped image to {image_path}")
                continue
            
            # Create img tag
            img_tag = etree.SubElement(body, "img")
            # The src path should be relative to the HTML file.
            relative_image_path = os.path.relpath(image_path, os.path.dirname(output_html_path))
            img_tag.set("src", relative_image_path.replace("\\\\", "/"))
            img_tag.set("style", f"position: absolute; left: {hpos}px; top: {vpos}px; width: {width}px; height: {height}px;")

        # Add fixed-position button
        original_scan_rel_path = os.path.relpath(original_scan_path, os.path.dirname(output_html_path))
        button = etree.SubElement(body, "a", href=original_scan_rel_path.replace("\\\\", "/"), style="position: fixed; bottom: 10px; right: 10px; padding: 10px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;")
        button.text = "View Original Scan"

        # Write the HTML to file
        with open(output_html_path, "wb") as f:
            f.write(etree.tostring(html_tag, pretty_print=True, method="html", encoding="utf-8"))

        logging.info(f"HTML file successfully generated at: {output_html_path}")
        return True

    except Exception as e:
        logging.error(f"An error occurred during HTML generation: {e}", exc_info=True)
        return False
