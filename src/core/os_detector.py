class OSDetector:
    """
    Detects the operating system of the remote server.
    """

    @staticmethod
    def detect(ssh_client) -> str:
        """
        Detect the remote OS.

        Returns:
            windows | linux
        """

        # Try Linux first
        status, output, _ = ssh_client.execute_command("uname")

        if status == 0 and output:
            return "linux"

        # Try Windows
        status, output, _ = ssh_client.execute_command("ver")

        if status == 0 and "Windows" in output:
            return "windows"

        raise RuntimeError("Unsupported operating system.")