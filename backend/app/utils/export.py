"""Data export utilities."""

import json
import csv
import xml.etree.ElementTree as ET
from typing import Dict, Any
from pathlib import Path
import pandas as pd


def export_data(data: Dict[str, Any], format: str, output_path: str) -> str:
    """
    Export data to specified format.

    Args:
        data: Data dictionary to export
        format: Export format (json, csv, xml, xlsx)
        output_path: Output file path

    Returns:
        str: Path to exported file
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if format == "json":
        return _export_json(data, output_path)
    elif format == "csv":
        return _export_csv(data, output_path)
    elif format == "xml":
        return _export_xml(data, output_path)
    elif format == "xlsx":
        return _export_xlsx(data, output_path)
    else:
        raise ValueError(f"Unsupported format: {format}")


def _export_json(data: Dict[str, Any], output_path: Path) -> str:
    """Export to JSON."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return str(output_path)


def _export_csv(data: Dict[str, Any], output_path: Path) -> str:
    """Export to CSV."""
    # Flatten the data structure for CSV
    rows = []

    if isinstance(data.get("extracted_data"), dict):
        rows.append(data["extracted_data"])
    elif isinstance(data.get("extracted_data"), list):
        rows = data["extracted_data"]
    else:
        # Create a single row with available data
        row = {
            "url": data.get("url", ""),
            "title": data.get("title", ""),
            "status_code": data.get("status_code", ""),
        }
        rows.append(row)

    if rows:
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

    return str(output_path)


def _export_xml(data: Dict[str, Any], output_path: Path) -> str:
    """Export to XML."""
    root = ET.Element("scraping_result")

    def dict_to_xml(parent, data_dict):
        for key, value in data_dict.items():
            if isinstance(value, dict):
                child = ET.SubElement(parent, str(key))
                dict_to_xml(child, value)
            elif isinstance(value, list):
                child = ET.SubElement(parent, str(key))
                for item in value:
                    if isinstance(item, dict):
                        item_elem = ET.SubElement(child, "item")
                        dict_to_xml(item_elem, item)
                    else:
                        item_elem = ET.SubElement(child, "item")
                        item_elem.text = str(item)
            else:
                child = ET.SubElement(parent, str(key))
                child.text = str(value) if value is not None else ""

    dict_to_xml(root, data)

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output_path, encoding='utf-8', xml_declaration=True)

    return str(output_path)


def _export_xlsx(data: Dict[str, Any], output_path: Path) -> str:
    """Export to Excel."""
    # Create a DataFrame from the data
    rows = []

    if isinstance(data.get("extracted_data"), dict):
        rows.append(data["extracted_data"])
    elif isinstance(data.get("extracted_data"), list):
        rows = data["extracted_data"]
    else:
        # Create a single row with metadata
        row = {
            "url": data.get("url", ""),
            "title": data.get("title", ""),
            "status_code": data.get("status_code", ""),
        }
        rows.append(row)

    df = pd.DataFrame(rows)

    # Write to Excel
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Scraped Data', index=False)

        # If there are images or links, add them to separate sheets
        if data.get("images"):
            images_df = pd.DataFrame(data["images"])
            images_df.to_excel(writer, sheet_name='Images', index=False)

        if data.get("links"):
            links_df = pd.DataFrame(data["links"])
            links_df.to_excel(writer, sheet_name='Links', index=False)

    return str(output_path)
