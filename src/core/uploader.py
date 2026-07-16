from pathlib import Path


class Uploader:
    """
    Uploads the appropriate AFC tool to the remote server.
    """

    def __init__(self, ssh_client, logger):
        self.ssh = ssh_client
        self.logger = logger

    def upload(self, os_type: str) -> str:
        """
        Upload AFC executable based on OS.

        Returns:
            Remote path of uploaded executable.
        """

        if os_type == "windows":
            local_file = Path("tools/windows/AFC.exe")
            remote_file = "C:/Windows/Temp/AFC.exe"

        elif os_type == "linux":
            local_file = Path("tools/linux/afc")
            remote_file = "/tmp/afc"

        else:
            raise ValueError(f"Unsupported OS: {os_type}")

        self.logger.info(f"Uploading {local_file.name}...")

        self.ssh.upload_file(str(local_file), remote_file)

        self.logger.info("Upload completed.")

        return remote_file