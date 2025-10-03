"""Utilities for generating HTML visualizations from ALTO XML files."""
from __future__ import annotations

import logging
import os
from typing import Dict

import cv2
from lxml import etree


def _build_namespace_map(root: etree._Element) -> Dict[str, str]:
    """Return a namespace map with an explicit prefix for ALTO elements."""
    namespace_map: Dict[str, str] = {}
    for prefix, uri in root.nsmap.items():
        if uri is None:
            continue
        if prefix is None:
            namespace_map["alto"] = uri
        else:
            namespace_map[prefix] = uri
    if "alto" not in namespace_map and None in root.nsmap and root.nsmap[None]:
        namespace_map["alto"] = root.nsmap[None]
    return namespace_map


def _ensure_directory(path: str) -> None:
    """Create the directory if it does not already exist."""
    os.makedirs(path, exist_ok=True)


def _relpath(path: str, start: str) -> str:
    """Return a path relative to ``start``. Fallback to absolute on failure."""
    try:
        return os.path.relpath(path, start)
    except ValueError:
        return os.path.abspath(path)


def create_html_from_alto(
    alto_path: str,
    output_html_path: str,
    image_dir_path: str,
    original_scan_path: str,
) -> bool:
    """Generate an HTML page and illustration assets from an ALTO XML file.

    Parameters
    ----------
    alto_path:
        Path to the ALTO XML file produced by OCR.
    output_html_path:
        Destination path for the generated HTML document.
    image_dir_path:
        Directory where cropped illustration images will be stored.
    original_scan_path:
        Path to the original scanned image used for extracting illustrations.

    Returns
    -------
    bool
        ``True`` if generation succeeds, otherwise ``False``.
    """

    logger = logging.getLogger(__name__)

    try:
        if not os.path.exists(alto_path):
            logger.error("ALTO file does not exist: %s", alto_path)
            return False

        if not os.path.exists(original_scan_path):
            logger.error("Original scan does not exist: %s", original_scan_path)
            return False

        _ensure_directory(os.path.dirname(output_html_path) or ".")
        _ensure_directory(image_dir_path)

        logger.info("Parsing ALTO XML: %s", alto_path)
        tree = etree.parse(alto_path)
        root = tree.getroot()
        namespaces = _build_namespace_map(root)

        logger.debug("Namespaces resolved for ALTO parsing: %s", namespaces)

        # Prepare HTML skeleton
        html_root = etree.Element("html")
        head = etree.SubElement(html_root, "head")
        etree.SubElement(head, "meta", attrib={"charset": "utf-8"})
        etree.SubElement(head, "title").text = os.path.splitext(os.path.basename(alto_path))[0]
        etree.SubElement(head, "link", attrib={"rel": "stylesheet", "href": "style.css"})

        body = etree.SubElement(html_root, "body", attrib={"style": "position: relative;"})

        # Render Strings as absolutely-positioned spans
        for string_el in tree.findall(".//alto:String", namespaces=namespaces):
            content = string_el.get("CONTENT", "")
            hpos = string_el.get("HPOS", "0")
            vpos = string_el.get("VPOS", "0")
            width = string_el.get("WIDTH", "0")
            height = string_el.get("HEIGHT", "0")

            span = etree.SubElement(body, "span")
            span.text = content
            span.set(
                "style",
                "; ".join(
                    [
                        "position: absolute",
                        f"left: {hpos}px",
                        f"top: {vpos}px",
                        f"width: {width}px",
                        f"height: {height}px",
                        "white-space: nowrap",
                    ]
                ),
            )

        # Load the original image once for illustration cropping
        logger.info("Loading original scan for illustration extraction: %s", original_scan_path)
        original_image = cv2.imread(original_scan_path)
        if original_image is None:
            logger.error("Failed to load original scan image: %s", original_scan_path)
            return False

        image_height, image_width = original_image.shape[:2]

        html_dir = os.path.dirname(output_html_path) or "."
        illustration_count = 0

        for illustration_el in tree.findall(".//alto:Illustration", namespaces=namespaces):
            hpos = float(illustration_el.get("HPOS", "0"))
            vpos = float(illustration_el.get("VPOS", "0"))
            width = float(illustration_el.get("WIDTH", "0"))
            height = float(illustration_el.get("HEIGHT", "0"))

            x1 = max(int(round(hpos)), 0)
            y1 = max(int(round(vpos)), 0)
            x2 = min(int(round(hpos + width)), image_width)
            y2 = min(int(round(vpos + height)), image_height)

            if x2 <= x1 or y2 <= y1:
                logger.warning(
                    "Skipping illustration with invalid bounds: HPOS=%s VPOS=%s WIDTH=%s HEIGHT=%s",
                    hpos,
                    vpos,
                    width,
                    height,
                )
                continue

            crop = original_image[y1:y2, x1:x2]
            if crop.size == 0:
                logger.warning("Skipping empty crop for illustration at (%s, %s)", hpos, vpos)
                continue

            illustration_count += 1
            image_name = f"illustration_{illustration_count:03}.png"
            image_path = os.path.join(image_dir_path, image_name)
            cv2.imwrite(image_path, crop)

            rel_image_path = _relpath(image_path, html_dir)
            img = etree.SubElement(
                body,
                "img",
                attrib={
                    "src": rel_image_path,
                    "alt": f"Illustration {illustration_count}",
                    "style": "; ".join(
                        [
                            "position: absolute",
                            f"left: {hpos}px",
                            f"top: {vpos}px",
                            f"width: {width}px",
                            f"height: {height}px",
                        ]
                    ),
                },
            )
            img.tail = "\n"

        # Add button linking to the original scan
        rel_original = _relpath(original_scan_path, html_dir)
        button_style = (
            "position: fixed; right: 20px; bottom: 20px; padding: 10px 15px; "
            "background-color: rgba(0, 0, 0, 0.7); color: #fff; text-decoration: none; "
            "border-radius: 4px; font-family: sans-serif;"
        )
        button = etree.SubElement(
            body,
            "a",
            attrib={"href": rel_original, "target": "_blank", "style": button_style},
        )
        button.text = "View Original Scan"

        html_content = etree.tostring(html_root, pretty_print=True, encoding="unicode", method="html")

        with open(output_html_path, "w", encoding="utf-8") as html_file:
            html_file.write("<!DOCTYPE html>\n" + html_content)

        logger.info("HTML generated at: %s", output_html_path)
        logger.info("Extracted %d illustrations to %s", illustration_count, image_dir_path)
        return True

    except Exception:  # pragma: no cover - logging the exception is the main goal
        logger.exception("Failed to create HTML from ALTO: %s", alto_path)
        return False


def generate_html(alto_path: str, output_dir: str) -> str:
    """Deprecated stub maintained for earlier imports.

    The new :func:`create_html_from_alto` function requires explicit paths for
    both the output HTML and the directory that will house extracted
    illustrations, along with the original scan used for cropping. Because that
    information cannot be derived from the limited parameters accepted by this
    legacy function, it now raises a :class:`NotImplementedError` to encourage
    callers to migrate.
    """

    raise NotImplementedError(
        "generate_html has been replaced by create_html_from_alto. "
        "Call create_html_from_alto with explicit output paths and the "
        "original scan image."
    )
