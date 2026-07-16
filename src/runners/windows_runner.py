from pathlib import Path
from src.runners.base_runner import BaseRunner
from src.parsers.afc_parser import AFCParser


class WindowsRunner(BaseRunner):

    def run(self, config: dict):
        self.logger.info("Starting AFC Windows workflow...")

        action = config.get("action", "dump")
        options = config.get("options", {})
        reboot_after_apply = config.get("reboot_after_apply", False)

        executable = self.uploader.upload("windows")

        if action == "version":
            status, output, error = self.executor.execute(
                "windows", executable, "-v"
            )
            if status != 0:
                raise RuntimeError(f"Failed to get version: {error}")
            self.logger.info(f"AFC Tool Version on Remote: {output}")
            return None

        elif action == "restore":
            self.logger.info("Restoring BIOS settings to VFR defaults...")
            status, output, error = self.executor.execute(
                "windows", executable, "-r"
            )
            if status != 0:
                raise RuntimeError(f"Failed to restore defaults: {error}")
            self.logger.info(output)

            if reboot_after_apply:
                self.executor.reboot("windows")
            return None

        elif action == "modify":
            if not options:
                self.logger.warning("No options specified to modify.")
                return None

            modify_str = " ".join([f"{k}={v}" for k, v in options.items()])
            self.logger.info(f"Modifying options: {modify_str}")
            status, output, error = self.executor.execute(
                "windows", executable, f"-m {modify_str}"
            )
            if status != 0:
                raise RuntimeError(f"Failed to modify options: {error}")
            self.logger.info(output)

            if reboot_after_apply:
                self.executor.reboot("windows")
            return None

        elif action == "dump":
            self.logger.info("Dumping BIOS settings...")
            status, output, error = self.executor.execute(
                "windows", executable, "-p"
            )
            if status != 0:
                raise RuntimeError(f"Failed to dump settings: {error}")

            remote_output = "C:/Windows/Temp/bios_options_dumped.xml"
            local_xml = (
                Path("outputs/windows")
                / self.ssh.server.name
                / "bios_options_dumped.xml"
            )
            local_json = (
                Path("outputs/windows")
                / self.ssh.server.name
                / "bios_options_dumped.json"
            )

            self.downloader.download(remote_output, str(local_xml))

            parser = AFCParser(self.logger)
            parser.parse(str(local_xml), str(local_json))

            self.logger.info("Windows workflow completed.")
            return local_json

        else:
            raise ValueError(f"Unsupported action: {action}")