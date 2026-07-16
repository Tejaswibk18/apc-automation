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
                os_type=parser.get(section, "os_type", fallback=None),
            )


            servers.append(server)

        return servers

    def load_config(self, config_file: str = "config/config.ini") -> dict:
        """
        Loads the general configuration from config.ini, preserving case of options.
        """
        path = Path(config_file)
        if not path.exists():
            return {
                "action": "dump",
                "reboot_after_apply": False,
                "options": {}
            }

        parser = ConfigParser()
        parser.optionxform = str
        parser.read(path)

        config = {
            "action": "dump",
            "reboot_after_apply": False,
            "options": {}
        }

        if parser.has_section("settings"):
            config["action"] = parser.get("settings", "action", fallback="dump")
            config["reboot_after_apply"] = parser.getboolean("settings", "reboot_after_apply", fallback=False)

        if parser.has_section("options"):
            for name in parser.options("options"):
                config["options"][name] = parser.get("options", name)

        return config