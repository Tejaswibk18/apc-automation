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

        if not xml_file.exists():
            raise FileNotFoundError(f"XML file not found: {xml_file}")

        self.logger.info(f"Parsing XML file: {xml_file}")

        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
        except ET.ParseError as e:
            self.logger.warning(
                f"Failed parsing XML with standard ET: {e}. Trying cleanup..."
            )
            try:
                # Filter out invalid characters if any
                with open(xml_file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                root = ET.fromstring(content)
            except Exception as ex:
                self.logger.error(f"Failed cleaning XML: {ex}")
                raise

        questions = []
        settings = {}

        # Recursively extract questions and auto-generate cmd_name if missing
        self._extract_questions(root, "", questions, settings)

        data = {
            "settings": settings,
            "questions": questions
        }

        json_file.parent.mkdir(parents=True, exist_ok=True)

        with open(json_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        self.logger.info(f"JSON saved to {json_file}")

        return data

    def _extract_questions(self, element, parent_name, questions, settings):
        current_name = parent_name
        if element.tag in ["form", "question"]:
            name_attr = element.attrib.get("name", "")
            # Remove spaces, replace special characters
            clean_name = name_attr.replace(" ", "").replace("&", "_")
            if current_name == "":
                current_name = clean_name
            else:
                current_name = f"{current_name}.{clean_name}"

        if element.tag == "question":
            cmd_name = element.attrib.get("cmd_name", current_name)

            question_data = {
                "name": element.attrib.get("name", ""),
                "cmd_name": cmd_name,
                "type": element.attrib.get("type", ""),
                "size": element.attrib.get("size", ""),
                "varid": element.attrib.get("varid", ""),
                "varoffset": element.attrib.get("varoffset", ""),
                "help": "",
                "options": [],
                "current": "",
                "default": ""
            }

            for child in element:
                if child.tag == "help":
                    question_data["help"] = child.text.strip() if child.text else ""
                elif child.tag == "option":
                    question_data["options"].append({
                        "name": child.attrib.get("name", ""),
                        "value": child.attrib.get("value", "")
                    })
                elif child.tag == "current":
                    question_data["current"] = child.text.strip() if child.text else ""
                elif child.tag == "default":
                    question_data["default"] = child.text.strip() if child.text else ""

            questions.append(question_data)
            if cmd_name:
                settings[cmd_name] = question_data["current"]
            return

        for child in element:
            self._extract_questions(child, current_name, questions, settings)