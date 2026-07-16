from src.core.config_loader import ConfigLoader
from src.core.os_detector import OSDetector
from src.core.ssh_client import SSHClient
from src.runners.runner_factory import RunnerFactory


class AFCAutomation:
    """
    Main AFC Automation workflow.
    """

    def __init__(self, logger, config: dict = None, servers_file: str = None):
        self.logger = logger
        self.config = config or {
            "action": "dump",
            "reboot_after_apply": False,
            "options": {}
        }
        self.loader = (
            ConfigLoader(servers_file) if servers_file else ConfigLoader()
        )

    def run(self):
        servers = self.loader.load_servers()

        for server in servers:

            self.logger.info("=" * 60)
            self.logger.info(f"Processing {server.name}")

            ssh = SSHClient(server, self.logger)

            try:
                ssh.connect()

                if not server.os_type:
                    server.os_type = OSDetector.detect(ssh)
                    self.logger.info(f"Detected OS: {server.os_type}")
                else:
                    self.logger.info(f"Using configured OS: {server.os_type}")


                runner = RunnerFactory.get_runner(
                    server.os_type,
                    ssh,
                    self.logger
                )

                output_file = runner.run(self.config)


                if output_file:
                    self.logger.info(
                        f"Artifacts saved to {output_file}"
                    )

            except Exception as e:
                self.logger.error(
                    f"{server.name} failed : {e}"
                )

            finally:
                ssh.disconnect()