from src.runners.windows_runner import WindowsRunner
from src.runners.linux_runner import LinuxRunner
from src.runners.uefi_runner import UEFIShellRunner


class RunnerFactory:
    """
    Creates the appropriate runner based on the OS.
    """

    @staticmethod
    def get_runner(os_type: str, ssh_client, logger):
        if os_type == "windows":
            return WindowsRunner(ssh_client, logger)

        if os_type == "linux":
            return LinuxRunner(ssh_client, logger)

        if os_type == "uefi":
            return UEFIShellRunner(ssh_client, logger)

        raise ValueError(f"Unsupported OS: {os_type}")