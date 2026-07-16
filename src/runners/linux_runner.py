from pathlib import Path

from src.runners.base_runner import BaseRunner


class LinuxRunner(BaseRunner):

    def run(self):
        self.logger.info("Starting AFC Linux workflow...")

        executable = self.uploader.upload("linux")

        status, output, error = self.executor.execute(
            "linux",
            executable
        )

        if status != 0:
            raise RuntimeError(error)

        # Update this after AFC output filename is known
        remote_output = "/tmp/afc_output.txt"

        local_output = Path(
            "outputs/linux"
        ) / self.ssh.server.name / "afc_output.txt"

        self.downloader.download(
            remote_output,
            str(local_output)
        )

        self.logger.info("Linux workflow completed.")

        return local_output