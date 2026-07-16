class OSDetector:
    """
    Detects the operating system of the remote server.
    """

    @staticmethod
    def detect(ssh_client) -> str:
        """
        Detect the remote OS.

        Returns:
            windows | linux | uefi
        """

        # Try Linux first
        status, output, _ = ssh_client.execute_command("uname")

        if status == 0 and output and "uname" not in output.lower():
            return "linux"

        # Try Windows / UEFI
        status, output, _ = ssh_client.execute_command("ver")

        if status == 0 and output:
            if "Windows" in output:
                return "windows"
            if "UEFI" in output or "EFI" in output or "Shell" in output:
                return "uefi"

        # Check if we are in UEFI Shell using help command
        status, output, _ = ssh_client.execute_command("help")
        if status == 0 and ("shell" in output.lower() or "uefi" in output.lower() or "efi" in output.lower()):
            return "uefi"

        raise RuntimeError("Unsupported operating system.")