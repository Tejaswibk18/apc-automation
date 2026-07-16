from configparser import ConfigParser
from pathlib import Path

from src.models.server import Server


class ConfigLoader:
    """
    Loads server configuration from servers.ini.
    """

    def __init__(self, config_file: str = "config/servers.ini"):
        self.config_file = Path(config_file)

    def load_servers(self) -> list[Server]:
        parser = ConfigParser()
        parser.read(self.config_file)

        servers = []

        for section in parser.sections():
            server = Server(
                name=section,
                host=parser.get(section, "host"),
                username=parser.get(section, "username"),
                password=parser.get(section, "password", fallback=None),
                key_file=parser.get(section, "key_file", fallback=None),
                port=parser.getint(section, "port", fallback=22),
            )

            servers.append(server)

        return servers