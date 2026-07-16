from abc import ABC, abstractmethod

from src.core.uploader import Uploader
from src.core.executor import Executor
from src.core.downloader import Downloader


class BaseRunner(ABC):
    """
    Base runner for AFC execution.
    """

    def __init__(self, ssh_client, logger):
        self.ssh = ssh_client
        self.logger = logger

        self.uploader = Uploader(ssh_client, logger)
        self.executor = Executor(ssh_client, logger)
        self.downloader = Downloader(ssh_client, logger)

    @abstractmethod
    def run(self):
        """
        Execute AFC workflow.
        """
        pass