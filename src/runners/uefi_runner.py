import xml.etree.ElementTree as ET
from pathlib import Path
from src.runners.base_runner import BaseRunner
from src.parsers.afc_parser import AFCParser


class UEFIShellRunner(BaseRunner):

    def run(self, config: dict):
        self.logger.info("Starting AFC UEFI Shell workflow...")

        action = config.get("action", "dump")
        options = config.get("options", {})
        reboot_after_apply = config.get("reboot_after_apply", False)

        executable = self.uploader.upload("uefi")

        if action == "version":
            # Afc.efi does not have a formal version command, but running it without arguments
            # usually prints tool info.
            status, output, error = self.executor.execute(
                "uefi", executable, ""
            )
            self.logger.info(f"AFC EFI Tool Execution:\n{output or error}")
            return None

        elif action == "dump":
            self.logger.info("Dumping BIOS settings in UEFI Shell...")
            # Generate the bios_options_engine.xml
            status, output, error = self.executor.execute(
                "uefi", executable, "-o bios_options_engine.xml"
            )
            if status != 0:
                raise RuntimeError(f"Failed to dump settings: {error}")

            remote_output = "bios_options_engine.xml"
            local_xml = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_dumped.xml"
            )
            local_json = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_dumped.json"
            )

            self.downloader.download(remote_output, str(local_xml))

            parser = AFCParser(self.logger)
            parser.parse(str(local_xml), str(local_json))

            self.logger.info("UEFI Shell dump workflow completed.")
            return local_json

        elif action == "modify":
            if not options:
                self.logger.warning("No options specified to modify.")
                return None

            self.logger.info("Dumping current settings to determine delta...")
            # Step 1: Dump XML from UEFI shell
            status, output, error = self.executor.execute(
                "uefi", executable, "-o bios_options_engine.xml"
            )
            if status != 0:
                raise RuntimeError(f"Failed to dump BIOS XML: {error}")

            local_temp_xml = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_temp.xml"
            )
            local_modified_xml = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_modified.xml"
            )

            # Step 2: Download raw XML to parser machine
            self.downloader.download("bios_options_engine.xml", str(local_temp_xml))

            # Step 3: Modify XML locally
            self.logger.info(f"Modifying options locally in XML: {options}")
            tree = ET.parse(local_temp_xml)
            root = tree.getroot()

            # Helper to add cmd_name dynamically and modify matching nodes
            self._modify_xml_tree(root, "", options)

            # Save modified XML locally
            local_modified_xml.parent.mkdir(parents=True, exist_ok=True)
            tree.write(local_modified_xml, xml_declaration=True, encoding="utf-8")

            # Step 4: Upload modified XML back to UEFI shell
            self.logger.info("Uploading modified XML back to UEFI shell...")
            self.uploader.ssh.upload_file(
                str(local_modified_xml), "bios_options_modified.xml"
            )

            # Step 5: Apply modifications on UEFI Shell SUT
            self.logger.info("Applying modified XML...")
            status, output, error = self.executor.execute(
                "uefi", executable, "-i bios_options_modified.xml"
            )
            if status != 0:
                raise RuntimeError(f"Failed to apply modifications: {error}")
            self.logger.info(output)

            # Cleanup remote temp files
            try:
                self.ssh.remove_file("bios_options_engine.xml")
                self.ssh.remove_file("bios_options_modified.xml")
            except Exception as e:
                self.logger.warning(f"Could not clean up temporary UEFI files: {e}")

            if reboot_after_apply:
                self.executor.reboot("uefi")
            return None

        elif action == "restore":
            self.logger.info("Restoring BIOS settings to VFR defaults in UEFI Shell...")
            # Step 1: Dump XML from UEFI shell
            status, output, error = self.executor.execute(
                "uefi", executable, "-o bios_options_engine.xml"
            )
            if status != 0:
                raise RuntimeError(f"Failed to dump BIOS XML: {error}")

            local_temp_xml = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_temp.xml"
            )
            local_modified_xml = (
                Path("outputs/uefi")
                / self.ssh.server.name
                / "bios_options_modified.xml"
            )

            # Step 2: Download raw XML to parser machine
            self.downloader.download("bios_options_engine.xml", str(local_temp_xml))

            # Step 3: Modify XML locally to restore default values
            tree = ET.parse(local_temp_xml)
            root = tree.getroot()

            self._restore_xml_tree(root)

            # Save modified XML locally
            local_modified_xml.parent.mkdir(parents=True, exist_ok=True)
            tree.write(local_modified_xml, xml_declaration=True, encoding="utf-8")

            # Step 4: Upload modified XML back to UEFI shell
            self.uploader.ssh.upload_file(
                str(local_modified_xml), "bios_options_modified.xml"
            )

            # Step 5: Apply modifications on UEFI Shell SUT
            status, output, error = self.executor.execute(
                "uefi", executable, "-i bios_options_modified.xml"
            )
            if status != 0:
                raise RuntimeError(f"Failed to restore BIOS defaults: {error}")
            self.logger.info(output)

            # Cleanup remote temp files
            try:
                self.ssh.remove_file("bios_options_engine.xml")
                self.ssh.remove_file("bios_options_modified.xml")
            except Exception as e:
                self.logger.warning(f"Could not clean up temporary UEFI files: {e}")

            if reboot_after_apply:
                self.executor.reboot("uefi")
            return None

        else:
            raise ValueError(f"Unsupported action: {action}")

    def _modify_xml_tree(self, element, parent_name, options):
        current_name = parent_name
        if element.tag in ["form", "question"]:
            name_attr = element.attrib.get("name", "")
            clean_name = name_attr.replace(" ", "").replace("&", "_")
            if current_name == "":
                current_name = clean_name
            else:
                current_name = f"{current_name}.{clean_name}"

        if element.tag == "question":
            cmd_name = element.attrib.get("cmd_name", current_name)
            if cmd_name in options:
                target_value = options[cmd_name]
                new_value = target_value

                # Match values inside option list
                option_dict = {}
                for child in element:
                    if child.tag == "option":
                        option_dict[child.attrib.get("name", "")] = child.attrib.get("value", "")

                # Check for exact option name match or case-insensitive match
                matched_name = None
                for name in option_dict:
                    if name.lower() == target_value.lower():
                        matched_name = name
                        break

                if matched_name:
                    new_value = matched_name
                else:
                    try:
                        if target_value.startswith(("0x", "0X")):
                            target_value_uni = int(target_value, base=16)
                        else:
                            target_value_uni = int(target_value)
                    except ValueError:
                        target_value_uni = None

                    if target_value_uni is not None:
                        for opt_name, opt_val in option_dict.items():
                            try:
                                opt_val_uni = int(opt_val, base=16) if opt_val.startswith(("0x", "0X")) else int(opt_val)
                            except ValueError:
                                opt_val_uni = None

                            if target_value_uni == opt_val_uni:
                                new_value = opt_name
                                break

                # Create modify element
                modify_element = ET.Element("modify")
                modify_element.text = new_value
                modify_element.tail = "\n"
                element.append(modify_element)
                self.logger.info(f"Added <modify>{new_value}</modify> to {cmd_name}")
            return

        for child in element:
            self._modify_xml_tree(child, current_name, options)

    def _restore_xml_tree(self, element):
        if element.tag == "question":
            curr_setting = None
            vfr_default = None
            for child in element:
                if child.tag == "current":
                    curr_setting = child.text.strip() if child.text else None
                elif child.tag == "default":
                    vfr_default = child.text.strip() if child.text else None

            if curr_setting and vfr_default and curr_setting != vfr_default:
                modify_element = ET.Element("modify")
                modify_element.text = vfr_default
                modify_element.tail = "\n"
                element.append(modify_element)
                self.logger.info(f"Restoring {element.attrib.get('name')} to default {vfr_default}")
            return

        for child in element:
            self._restore_xml_tree(child)
