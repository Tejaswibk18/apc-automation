from pathlib import Path


class Downloader:
    """
    Downloads AFC output files from the remote server.
    """

    def __init__(self, ssh_client, logger):
        self.ssh = ssh_client
        self.logger = logger

    def download(self, remote_file: str, local_file: str):
        """
        Download a file from the remote server.
        """

        Path(local_file).parent.mkdir(parents=True, exist_ok=True)

        self.logger.info(f"Downloading {remote_file}")

        self.ssh.download_file(remote_file, local_file)

        self.logger.info("Download completed.")