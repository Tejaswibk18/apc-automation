from pathlib import Path
import json
import xml.etree.ElementTree as ET


class AFCParser:
    """
    Parses AFC XML output and converts it to JSON.
    """

    def __init__(self, logger):
        self.logger = logger

    def parse(self, xml_file: str, json_file: str):
        """
        Parse AFC XML and save as JSON.
        """

        xml_file = Path(xml_file)
        json_file = Path(json_file)

        tree = ET.parse(xml_file)
        root = tree.getroot()

        data = self._xml_to_dict(root)

        json_file.parent.mkdir(parents=True, exist_ok=True)

        with open(json_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        self.logger.info(f"JSON saved to {json_file}")

        return data

    def _xml_to_dict(self, element):
        children = list(element)

        if not children:
            return element.text.strip() if element.text else ""

        result = {}

        for child in children:
            result[child.tag] = self._xml_to_dict(child)

        return result