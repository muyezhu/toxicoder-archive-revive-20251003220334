import os
import unittest
import cv2
import numpy as np
from lxml import etree
from src.generate_html import create_html_from_alto


class TestGenerateHtml(unittest.TestCase):
    def setUp(self):
        """Set up a temporary directory and sample files for testing."""
        self.test_dir = "temp_test_dir"
        os.makedirs(self.test_dir, exist_ok=True)

        self.alto_path = os.path.join(self.test_dir, "sample.xml")
        self.output_html_path = os.path.join(self.test_dir, "output.html")
        self.image_dir_path = os.path.join(self.test_dir, "images")
        self.original_scan_path = os.path.join(self.test_dir, "scan.png")

        # Create a dummy ALTO XML file
        self.create_dummy_alto()
        # Create a dummy image file
        self.create_dummy_image()

        # Create an empty ALTO XML file
        self.empty_alto_path = os.path.join(self.test_dir, "empty.xml")
        with open(self.empty_alto_path, "w") as f:
            pass

        # Create and ALTO XML file with syntax errors
        self.bad_alto_path = os.path.join(self.test_dir, "bad.xml")
        with open(self.bad_alto_path, "w") as bad, open(self.alto_path, "r") as good:
            good_contents = good.read()
            bad_contents = good_contents[:50]  # truncate the contents, causing a syntax error
            bad.write(bad_contents)

    def tearDown(self):
        """Clean up the temporary directory and files after testing."""
        import shutil

        shutil.rmtree(self.test_dir)

    def create_dummy_alto(self):
        """Creates a simplified ALTO XML file for testing purposes."""
        alto_root = etree.Element("alto", xmlns="http://www.loc.gov/standards/alto/ns-v3#")
        description = etree.SubElement(alto_root, "Description")
        measurement_unit = etree.SubElement(description, "MeasurementUnit")
        measurement_unit.text = "pixel"

        layout = etree.SubElement(alto_root, "Layout")
        page = etree.SubElement(layout, "Page", ID="PAGE1", HEIGHT="1000", WIDTH="800")
        print_space = etree.SubElement(page, "PrintSpace", HPOS="0", VPOS="0", WIDTH="800", HEIGHT="1000")

        # A text block
        text_block = etree.SubElement(
            print_space,
            "TextBlock",
            ID="TB1",
            HPOS="100",
            VPOS="100",
            WIDTH="200",
            HEIGHT="50",
        )
        text_line = etree.SubElement(
            text_block, "TextLine", HPOS="100", VPOS="100", WIDTH="200", HEIGHT="50"
        )
        string = etree.SubElement(
            text_line,
            "String",
            ID="S1",
            CONTENT="Hello",
            HPOS="100",
            VPOS="100",
            WIDTH="100",
            HEIGHT="50",
        )
        etree.SubElement(text_line, "SP", WIDTH="10")
        string2 = etree.SubElement(
            text_line,
            "String",
            ID="S2",
            CONTENT="World",
            HPOS="210",
            VPOS="100",
            WIDTH="90",
            HEIGHT="50",
        )

        # An illustration block
        illustration = etree.SubElement(
            print_space,
            "Illustration",
            ID="ILL1",
            HPOS="300",
            VPOS="300",
            WIDTH="150",
            HEIGHT="100",
        )

        tree = etree.ElementTree(alto_root)
        tree.write(
            self.alto_path, pretty_print=True, xml_declaration=True, encoding="UTF-8"
        )

    def create_dummy_image(self):
        """Creates a blank dummy image."""
        dummy_image = np.zeros((1000, 800, 3), dtype=np.uint8)
        dummy_image.fill(255)  # White background
        # Draw a rectangle to simulate the illustration area
        cv2.rectangle(dummy_image, (300, 300), (450, 400), (0, 255, 0), -1)
        cv2.imwrite(self.original_scan_path, dummy_image)

    def test_bad_xml(self):
        result = create_html_from_alto(
            self.bad_alto_path,
            self.output_html_path,
            self.image_dir_path,
            self.original_scan_path,
        )
        self.assertFalse(result)

    def test_empty_xml(self):
        result = create_html_from_alto(
            self.empty_alto_path,
            self.output_html_path,
            self.image_dir_path,
            self.original_scan_path,
        )
        self.assertFalse(result)

    def test_html_generation(self):
        """Test the overall HTML generation process."""
        result = create_html_from_alto(
            self.alto_path,
            self.output_html_path,
            self.image_dir_path,
            self.original_scan_path,
        )

        self.assertTrue(result)

        # Check if HTML file was created
        self.assertTrue(os.path.exists(self.output_html_path))

        # Check if the image directory and the extracted image exist
        self.assertTrue(os.path.exists(self.image_dir_path))
        extracted_image_path = os.path.join(self.image_dir_path, "illustration_0.png")
        self.assertTrue(os.path.exists(extracted_image_path))

        # Parse the generated HTML for more robust checking
        parser = etree.HTMLParser()
        tree = etree.parse(self.output_html_path, parser)

        # Check for span elements and their content/style
        spans = tree.xpath("//span")
        self.assertEqual(len(spans), 2)
        self.assertEqual(spans[0].text, "Hello")
        self.assertEqual(
            spans[0].get("style"),
            "position: absolute; left: 100px; top: 100px; width: 100px; height: 50px;",
        )
        self.assertEqual(spans[1].text, "World")
        self.assertEqual(
            spans[1].get("style"),
            "position: absolute; left: 210px; top: 100px; width: 90px; height: 50px;",
        )

        # Check for the img element and its attributes
        imgs = tree.xpath("//img")
        self.assertEqual(len(imgs), 1)
        self.assertEqual(
            imgs[0].get("src").replace("\\", "/"), "images/illustration_0.png"
        )
        self.assertEqual(
            imgs[0].get("style"),
            "position: absolute; left: 300px; top: 300px; width: 150px; height: 100px;",
        )

        # Check for the anchor tag (button)
        links = tree.xpath("//a")
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].get("href").replace("\\", "/"), "scan.png")
        self.assertEqual(links[0].text, "View Original Scan")


if __name__ == "__main__":
    unittest.main()
