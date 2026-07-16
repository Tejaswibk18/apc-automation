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
        Upload AFC executable(s) based on OS.

        Returns:
            Remote path of the primary wrapper/executable to run.
        """

        if os_type == "windows":
            local_wrapper = Path("tools/windows/fw_config.exe")
            remote_wrapper = "C:/Windows/Temp/fw_config.exe"
            local_engine = Path("tools/windows/Afc.exe")
            remote_engine = "C:/Windows/Temp/Afc.exe"

            self.logger.info(f"Uploading {local_wrapper.name} and {local_engine.name}...")
            self.ssh.upload_file(str(local_wrapper), remote_wrapper)
            self.ssh.upload_file(str(local_engine), remote_engine)
            return remote_wrapper

        elif os_type == "linux":
            local_wrapper = Path("tools/linux/fw_config")
            remote_wrapper = "/tmp/fw_config"
            local_engine = Path("tools/linux/Afc")
            remote_engine = "/tmp/Afc"

            self.logger.info(f"Uploading {local_wrapper.name} and {local_engine.name}...")
            self.ssh.upload_file(str(local_wrapper), remote_wrapper)
            self.ssh.upload_file(str(local_engine), remote_engine)

            # Make them executable
            self.ssh.execute_command(f"chmod +x {remote_wrapper}")
            self.ssh.execute_command(f"chmod +x {remote_engine}")
            return remote_wrapper

        elif os_type == "uefi":
            local_file = Path("tools/uefi/Afc.efi")
            remote_file = "Afc.efi"

            self.logger.info(f"Uploading {local_file.name}...")
            self.ssh.upload_file(str(local_file), remote_file)
            return remote_file

        else:
            raise ValueError(f"Unsupported OS: {os_type}")