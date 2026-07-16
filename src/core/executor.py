class Executor:
    """
    Executes the AFC tool on the remote server.
    """

    def __init__(self, ssh_client, logger):
        self.ssh = ssh_client
        self.logger = logger

    def execute(self, os_type: str, executable_path: str):
        """
        Execute AFC based on the OS.

        Returns:
            (exit_status, stdout, stderr)
        """

        if os_type == "windows":
            command = f'"{executable_path}"'

        elif os_type == "linux":
            self.ssh.execute_command(f"chmod +x {executable_path}")
            command = executable_path

        else:
            raise ValueError(f"Unsupported OS: {os_type}")

        self.logger.info(f"Executing AFC on {os_type}...")

        status, output, error = self.ssh.execute_command(command)

        if status == 0:
            self.logger.info("AFC execution completed successfully.")
        else:
            self.logger.error("AFC execution failed.")

        return status, output, error