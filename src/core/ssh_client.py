from pathlib import Path

import paramiko

from src.models.server import Server


class SSHClient:
    """
    SSH client for connecting to remote servers.
    """

    def __init__(self, server: Server, logger):
        self.server = server
        self.logger = logger
        self.client = None
        self.sftp = None

    def connect(self):
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            connect_args = {
                "hostname": self.server.host,
                "port": self.server.port,
                "username": self.server.username,
                "timeout": 15,
            }

            if self.server.key_file:
                connect_args["key_filename"] = self.server.key_file
            else:
                connect_args["password"] = self.server.password

            self.client.connect(**connect_args)

            self.sftp = self.client.open_sftp()

            self.logger.info(f"Connected to {self.server.name}")

        except Exception as e:
            self.logger.error(f"Failed to connect to {self.server.name}: {e}")
            raise

    def execute_command(self, command: str):
        """
        Execute a command on the remote server.
        """

        stdin, stdout, stderr = self.client.exec_command(command)

        exit_status = stdout.channel.recv_exit_status()

        output = stdout.read().decode(errors="ignore").strip()
        error = stderr.read().decode(errors="ignore").strip()

        return exit_status, output, error

    def upload_file(self, local_path: str, remote_path: str):
        """
        Upload a file to the remote server.
        """

        self.sftp.put(local_path, remote_path)

        self.logger.info(f"Uploaded {Path(local_path).name}")

    def download_file(self, remote_path: str, local_path: str):
        """
        Download a file from the remote server.
        """

        Path(local_path).parent.mkdir(parents=True, exist_ok=True)

        self.sftp.get(remote_path, local_path)

        self.logger.info(f"Downloaded {Path(local_path).name}")

    def file_exists(self, remote_path: str) -> bool:
        """
        Check if a remote file exists.
        """

        try:
            self.sftp.stat(remote_path)
            return True
        except FileNotFoundError:
            return False

    def remove_file(self, remote_path: str):
        """
        Delete a remote file.
        """

        self.sftp.remove(remote_path)

    def disconnect(self):
        """
        Close SSH and SFTP connections.
        """

        if self.sftp:
            self.sftp.close()

        if self.client:
            self.client.close()

        self.logger.info(f"Disconnected from {self.server.name}")