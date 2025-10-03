#!/usr/bin/env python3
"""
Test script for the run_ocr.py OCR functionality.
Tests the perform_ocr function with various scenarios.
"""

import os
import sys
import tempfile
import shutil
import unittest
import logging
from pathlib import Path

# Add parent directory to path to import run_ocr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from run_ocr import perform_ocr, perform_ocr_batch


class TestOCRFunctionality(unittest.TestCase):
    """Test cases for the OCR functionality."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        # Create a temporary directory for test outputs
        cls.temp_dir = tempfile.mkdtemp(prefix="test_ocr_")
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        cls.logger = logging.getLogger(__name__)
        cls.logger.info(f"Created temporary test directory: {cls.temp_dir}")
        
        # Paths to test images
        cls.test_image_cleaned = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cleaned_image.png")
        cls.test_image_raw = os.path.join(os.path.dirname(os.path.dirname(__file__)), "raw_image.png")
        
    @classmethod
    def tearDownClass(cls):
        """Clean up test fixtures."""
        # Remove temporary directory
        if os.path.exists(cls.temp_dir):
            shutil.rmtree(cls.temp_dir)
            cls.logger.info(f"Cleaned up temporary directory: {cls.temp_dir}")
    
    def test_perform_ocr_with_cleaned_image(self):
        """Test OCR on a cleaned/preprocessed image."""
        if not os.path.exists(self.test_image_cleaned):
            self.skipTest(f"Test image not found: {self.test_image_cleaned}")
        
        output_path = os.path.join(self.temp_dir, "cleaned_alto.xml")
        
        # Perform OCR with default PSM
        result = perform_ocr(
            input_path=self.test_image_cleaned,
            output_alto_path=output_path,
            psm=3
        )
        
        # Assertions
        self.assertTrue(result, "OCR should return True for successful processing")
        self.assertTrue(os.path.exists(output_path), "Output ALTO XML file should exist")
        self.assertGreater(os.path.getsize(output_path), 0, "Output file should not be empty")
        
        # Verify it's valid XML by checking for ALTO tags
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('<?xml', content, "Output should be XML")
            self.assertIn('alto', content.lower(), "Output should contain ALTO tags")
    
    def test_perform_ocr_with_raw_image(self):
        """Test OCR on a raw image."""
        if not os.path.exists(self.test_image_raw):
            self.skipTest(f"Test image not found: {self.test_image_raw}")
        
        output_path = os.path.join(self.temp_dir, "raw_alto.xml")
        
        # Perform OCR with PSM 4 (single column)
        result = perform_ocr(
            input_path=self.test_image_raw,
            output_alto_path=output_path,
            psm=4
        )
        
        # Assertions
        self.assertTrue(result, "OCR should return True for successful processing")
        self.assertTrue(os.path.exists(output_path), "Output ALTO XML file should exist")
        self.assertGreater(os.path.getsize(output_path), 0, "Output file should not be empty")
    
    def test_perform_ocr_with_different_psm_modes(self):
        """Test OCR with different Page Segmentation Modes."""
        if not os.path.exists(self.test_image_cleaned):
            self.skipTest(f"Test image not found: {self.test_image_cleaned}")
        
        # Test common PSM modes
        psm_modes = [3, 4, 6, 11]  # Default, single column, uniform block, sparse text
        
        for psm in psm_modes:
            with self.subTest(psm=psm):
                output_path = os.path.join(self.temp_dir, f"test_psm_{psm}_alto.xml")
                
                result = perform_ocr(
                    input_path=self.test_image_cleaned,
                    output_alto_path=output_path,
                    psm=psm
                )
                
                self.assertTrue(result, f"OCR should succeed with PSM {psm}")
                self.assertTrue(os.path.exists(output_path), f"Output should exist for PSM {psm}")
    
    def test_perform_ocr_with_nonexistent_input(self):
        """Test OCR with non-existent input file."""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.png")
        output_path = os.path.join(self.temp_dir, "should_not_exist_alto.xml")
        
        result = perform_ocr(
            input_path=nonexistent_path,
            output_alto_path=output_path
        )
        
        # Should return False for non-existent input
        self.assertFalse(result, "OCR should return False for non-existent input")
        self.assertFalse(os.path.exists(output_path), "Output should not be created for invalid input")
    
    def test_perform_ocr_creates_output_directory(self):
        """Test that OCR creates output directory if it doesn't exist."""
        if not os.path.exists(self.test_image_cleaned):
            self.skipTest(f"Test image not found: {self.test_image_cleaned}")
        
        # Create a nested output path that doesn't exist
        nested_dir = os.path.join(self.temp_dir, "nested", "output", "dir")
        output_path = os.path.join(nested_dir, "test_alto.xml")
        
        result = perform_ocr(
            input_path=self.test_image_cleaned,
            output_alto_path=output_path
        )
        
        self.assertTrue(result, "OCR should succeed")
        self.assertTrue(os.path.exists(nested_dir), "Output directory should be created")
        self.assertTrue(os.path.exists(output_path), "Output file should exist")
    
    def test_perform_ocr_batch(self):
        """Test batch OCR processing."""
        # Prepare test images
        test_images = []
        if os.path.exists(self.test_image_cleaned):
            test_images.append(self.test_image_cleaned)
        if os.path.exists(self.test_image_raw):
            test_images.append(self.test_image_raw)
        
        if not test_images:
            self.skipTest("No test images available")
        
        output_dir = os.path.join(self.temp_dir, "batch_output")
        
        results = perform_ocr_batch(
            input_paths=test_images,
            output_dir=output_dir,
            psm=3,
            preserve_structure=False
        )
        
        # Check results
        self.assertEqual(len(results), len(test_images), "Should process all images")
        
        for input_path, output_path in results.items():
            with self.subTest(input_path=input_path):
                self.assertIsNotNone(output_path, f"Output path should not be None for {input_path}")
                self.assertTrue(os.path.exists(output_path), f"Output file should exist: {output_path}")
                self.assertGreater(os.path.getsize(output_path), 0, f"Output should not be empty: {output_path}")
    
    def test_output_file_overwrite(self):
        """Test that existing output files are properly overwritten."""
        if not os.path.exists(self.test_image_cleaned):
            self.skipTest(f"Test image not found: {self.test_image_cleaned}")
        
        output_path = os.path.join(self.temp_dir, "overwrite_test_alto.xml")
        
        # Create a dummy file to be overwritten
        with open(output_path, 'w') as f:
            f.write("This should be overwritten")
        
        original_size = os.path.getsize(output_path)
        
        # Perform OCR which should overwrite the file
        result = perform_ocr(
            input_path=self.test_image_cleaned,
            output_alto_path=output_path
        )
        
        self.assertTrue(result, "OCR should succeed")
        self.assertTrue(os.path.exists(output_path), "Output file should exist")
        
        # Check that file was actually overwritten (should be XML now)
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('<?xml', content, "File should be overwritten with XML content")
            self.assertNotIn("This should be overwritten", content, "Original content should be gone")


def run_integration_test():
    """
    Run a simple integration test using the actual images in the project.
    """
    print("\n" + "="*60)
    print("Running OCR Integration Test")
    print("="*60)
    
    # Setup paths
    workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cleaned_image = os.path.join(workspace_dir, "cleaned_image.png")
    raw_image = os.path.join(workspace_dir, "raw_image.png")
    output_dir = os.path.join(workspace_dir, "test_ocr_output")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Test with cleaned image if it exists
    if os.path.exists(cleaned_image):
        print(f"\nTesting with cleaned image: {cleaned_image}")
        output_path = os.path.join(output_dir, "cleaned_alto.xml")
        
        success = perform_ocr(cleaned_image, output_path, psm=3)
        
        if success:
            print(f"✓ Successfully generated ALTO XML: {output_path}")
            print(f"  File size: {os.path.getsize(output_path)} bytes")
        else:
            print(f"✗ Failed to process cleaned image")
    else:
        print(f"⚠ Cleaned image not found: {cleaned_image}")
    
    # Test with raw image if it exists
    if os.path.exists(raw_image):
        print(f"\nTesting with raw image: {raw_image}")
        output_path = os.path.join(output_dir, "raw_alto.xml")
        
        success = perform_ocr(raw_image, output_path, psm=3)
        
        if success:
            print(f"✓ Successfully generated ALTO XML: {output_path}")
            print(f"  File size: {os.path.getsize(output_path)} bytes")
        else:
            print(f"✗ Failed to process raw image")
    else:
        print(f"⚠ Raw image not found: {raw_image}")
    
    print(f"\nOutput files saved to: {output_dir}")
    print("="*60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test OCR functionality")
    parser.add_argument(
        "--integration",
        action="store_true",
        help="Run integration test with actual images"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    if args.integration:
        # Run integration test
        run_integration_test()
    else:
        # Run unit tests
        if args.verbose:
            verbosity = 2
        else:
            verbosity = 1
        
        # Run tests
        unittest.main(argv=[''], verbosity=verbosity, exit=False)