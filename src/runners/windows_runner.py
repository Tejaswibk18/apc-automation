from pathlib import Path

from src.runners.base_runner import BaseRunner


class WindowsRunner(BaseRunner):

    def run(self):
        self.logger.info("Starting AFC Windows workflow...")

        executable = self.uploader.upload("windows")

        status, output, error = self.executor.execute(
            "windows",
            executable
        )

        if status != 0:
            raise RuntimeError(error)

        # Update this after AFC output filename is known
        remote_output = "C:/Windows/Temp/afc_output.txt"

        local_output = Path(
            "outputs/windows"
        ) / self.ssh.server.name / "afc_output.txt"

        self.downloader.download(
            remote_output,
            str(local_output)
        )

        self.logger.info("Windows workflow completed.")

        return local_output