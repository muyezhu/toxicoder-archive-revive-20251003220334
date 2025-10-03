import os
import sys
import shutil
import unittest

# Add the root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import main

class TestPipeline(unittest.TestCase):

    def setUp(self):
        """Set up test directories and dummy files."""
        self.input_dir = 'test_input'
        self.output_dir = 'test_output'
        self.config_path = 'test_config.ini'
        self.image_filename = 'test_image.png'

        os.makedirs(self.input_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)

        # Create a dummy image file using OpenCV
        import cv2
        import numpy as np
        dummy_image = np.zeros((100, 100, 3), dtype=np.uint8)
        cv2.imwrite(os.path.join(self.input_dir, self.image_filename), dummy_image)

        # Create a dummy config file
        with open(self.config_path, 'w') as f:
            f.write('[OCR]\n')
            f.write('PSM = 3\n')

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.input_dir)
        shutil.rmtree(self.output_dir)
        os.remove(self.config_path)

    def test_pipeline_creates_output_files(self):
        """Test that the pipeline runs and creates the expected output files."""
        main(self.input_dir, self.output_dir, self.config_path)

        image_base_name = os.path.splitext(self.image_filename)[0]
        image_output_dir = os.path.join(self.output_dir, image_base_name)

        # Check for output directories
        self.assertTrue(os.path.isdir(os.path.join(self.output_dir, 'logs')))
        self.assertTrue(os.path.isdir(os.path.join(image_output_dir, 'preprocessed')))
        self.assertTrue(os.path.isdir(os.path.join(image_output_dir, 'ocr')))
        self.assertTrue(os.path.isdir(os.path.join(image_output_dir, 'rag')))
        self.assertTrue(os.path.isdir(os.path.join(image_output_dir, 'html')))

        # Check for output files
        self.assertTrue(os.path.exists(os.path.join(self.output_dir, 'logs', 'pipeline.log')))
        self.assertTrue(os.path.exists(os.path.join(image_output_dir, 'preprocessed', self.image_filename)))
        self.assertTrue(os.path.exists(os.path.join(image_output_dir, 'ocr', f'{image_base_name}.xml')))
        self.assertTrue(os.path.exists(os.path.join(image_output_dir, 'rag', f'{image_base_name}.json')))
        self.assertTrue(os.path.exists(os.path.join(image_output_dir, 'html', f'{image_base_name}.html')))

if __name__ == '__main__':
    unittest.main()
