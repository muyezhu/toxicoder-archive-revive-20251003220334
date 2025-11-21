import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from PIL import Image

# Add the root directory to the Python path to allow importing 'run_ocr'
sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))

from run_ocr import perform_ocr


class TestPerformOcr(unittest.TestCase):
    def setUp(self):
        """Set up a temporary directory and a dummy image for each test."""
        self.temp_dir = TemporaryDirectory()
        self.input_path = Path(self.temp_dir.name) / "test_image.png"
        self.output_path = Path(self.temp_dir.name) / "output.xml"

        # Create a simple black image for testing
        Image.new("RGB", (100, 100), color="black").save(self.input_path)

    def tearDown(self):
        """Clean up the temporary directory after each test."""
        self.temp_dir.cleanup()

    @patch("subprocess.run")
    def test_perform_ocr_success(self, mock_subprocess_run):
        """Test the successful execution of perform_ocr."""
        # Tesseract's output path before renaming
        tesseract_output_path = self.output_path.with_suffix("").with_suffix(".xml")

        # Mock a successful subprocess run
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Tesseract execution successful."
        mock_result.stderr = ""
        mock_subprocess_run.return_value = mock_result

        # Create a dummy output file as if Tesseract generated it
        def create_dummy_output(*args, **kwargs):
            tesseract_output_path.touch()
            return mock_result

        mock_subprocess_run.side_effect = create_dummy_output

        # Call the function
        success = perform_ocr(self.input_path, self.output_path, psm=4)

        # Assertions
        self.assertTrue(success)
        self.assertTrue(self.output_path.exists())

        # Verify subprocess.run was called correctly
        expected_command = [
            "tesseract",
            str(self.input_path),
            str(self.output_path.with_suffix("")),
            "-psm",
            "4",
            "alto",
        ]
        mock_subprocess_run.assert_called_once_with(
            expected_command, capture_output=True, text=True, check=False
        )

    @patch("subprocess.run")
    def test_perform_ocr_tesseract_fails(self, mock_subprocess_run):
        """Test perform_ocr when the Tesseract command fails."""
        # Mock a failed subprocess run
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stderr = "Error: Tesseract failed."
        mock_subprocess_run.return_value = mock_result

        # Call the function
        success = perform_ocr(self.input_path, self.output_path)

        # Assertions
        self.assertFalse(success)
        self.assertFalse(self.output_path.exists())

    def test_perform_ocr_input_not_found(self):
        """Test perform_ocr with a non-existent input file."""
        non_existent_input = Path(self.temp_dir.name) / "not_found.png"
        success = perform_ocr(non_existent_input, self.output_path)
        self.assertFalse(success)

    @patch("subprocess.run", side_effect=FileNotFoundError("tesseract not found"))
    def test_perform_ocr_tesseract_not_found(self, mock_subprocess_run):
        """Test perform_ocr when the Tesseract executable is not found."""
        success = perform_ocr(self.input_path, self.output_path)
        self.assertFalse(success)
        self.assertFalse(self.output_path.exists())


if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)