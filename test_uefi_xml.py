import xml.etree.ElementTree as ET
import unittest
from unittest.mock import MagicMock

# Import the runner
from src.runners.uefi_runner import UEFIShellRunner


class TestUEFIXMLEdit(unittest.TestCase):

    def setUp(self):
        # Mock SSH Client and Logger
        self.mock_ssh = MagicMock()
        self.mock_logger = MagicMock()
        self.runner = UEFIShellRunner(self.mock_ssh, self.mock_logger)

        # XML Template representing a typical BIOS options dump
        self.xml_template = """<?xml version="1.0" encoding="utf-8"?>
<bios_settings>
  <form name="AMDCBS CPU Common Options Core Watchdog">
    <question name="Core Watchdog Timer Enable" type="oneof" size="0x00000001" varid="0x5000" varoffset="0x0023" cmd_name="AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable">
      <help>Enable or disable CPU Watchdog Timer</help>
      <option name="Disabled" value="0x0" />
      <option name="Enabled" value="0x1" />
      <option name="Auto" value="0x3" />
      <current>Disabled</current>
    </question>
  </form>
</bios_settings>
"""

    def test_modify_with_hex_value(self):
        root = ET.fromstring(self.xml_template)
        options = {"AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable": "0x3"}
        
        self.runner._modify_xml_tree(root, "", options)
        
        # Verify the modify node is added with matching option name "Auto"
        question = root.find(".//question")
        modify_node = question.find("modify")
        self.assertIsNotNone(modify_node)
        self.assertEqual(modify_node.text, "Auto")

    def test_modify_with_decimal_value(self):
        root = ET.fromstring(self.xml_template)
        options = {"AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable": "1"}
        
        self.runner._modify_xml_tree(root, "", options)
        
        # Verify the modify node is added with matching option name "Enabled"
        question = root.find(".//question")
        modify_node = question.find("modify")
        self.assertIsNotNone(modify_node)
        self.assertEqual(modify_node.text, "Enabled")

    def test_modify_with_string_exact_value(self):
        root = ET.fromstring(self.xml_template)
        options = {"AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable": "Auto"}
        
        self.runner._modify_xml_tree(root, "", options)
        
        # Verify matching name matches case-sensitively
        question = root.find(".//question")
        modify_node = question.find("modify")
        self.assertIsNotNone(modify_node)
        self.assertEqual(modify_node.text, "Auto")

    def test_modify_with_string_case_insensitive(self):
        root = ET.fromstring(self.xml_template)
        options = {"AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable": "auto"}
        
        self.runner._modify_xml_tree(root, "", options)
        
        # Verify matching name works even with lowercase input
        question = root.find(".//question")
        modify_node = question.find("modify")
        self.assertIsNotNone(modify_node)
        self.assertEqual(modify_node.text, "Auto")

    def test_modify_with_unknown_value(self):
        root = ET.fromstring(self.xml_template)
        # 0x5 is not a valid option, should fall back to using the target value directly
        options = {"AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable": "0x5"}
        
        self.runner._modify_xml_tree(root, "", options)
        
        question = root.find(".//question")
        modify_node = question.find("modify")
        self.assertIsNotNone(modify_node)
        self.assertEqual(modify_node.text, "0x5")


if __name__ == "__main__":
    unittest.main()
