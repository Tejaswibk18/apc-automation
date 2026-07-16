from dataclasses import dataclass


@dataclass
class Server:
    """
    Represents a remote server.
    """

    name: str
    host: str
    username: str
    password: str | None = None
    key_file: str | None = None
    port: int = 22
    os_type: str | None = None