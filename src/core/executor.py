class Executor:
    """
    Executes the AFC tool on the remote server.
    """

    def __init__(self, ssh_client, logger):
        self.ssh = ssh_client
        self.logger = logger

    def execute(self, os_type: str, executable_path: str, args: str = ""):
        """
        Execute AFC based on the OS with optional arguments.

        Returns:
            (exit_status, stdout, stderr)
        """

        if os_type == "windows":
            command = f'cmd /c "cd C:\\Windows\\Temp && fw_config.exe {args}"'

        elif os_type == "linux":
            command = f'cd /tmp && sudo ./fw_config {args}'

        elif os_type == "uefi":
            command = f'Afc.efi {args}'

        else:
            raise ValueError(f"Unsupported OS: {os_type}")

        self.logger.info(f"Executing command: {command}")

        status, output, error = self.ssh.execute_command(command)

        if status == 0:
            self.logger.info("AFC execution completed successfully.")
        else:
            self.logger.error(f"AFC execution failed with status {status}. Error: {error}")

        return status, output, error

    def reboot(self, os_type: str):
        """
        Reboots the remote system.
        """
        if os_type == "windows":
            command = "shutdown /r /t 0 /f"
        elif os_type == "linux":
            command = "sudo reboot"
        elif os_type == "uefi":
            command = "reset"
        else:
            raise ValueError(f"Unsupported OS: {os_type}")

        self.logger.info(f"Rebooting remote {os_type} system...")
        try:
            self.ssh.execute_command(command)
        except Exception as e:
            self.logger.info(f"SSH connection closed as expected: {e}")