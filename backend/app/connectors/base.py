from abc import ABC, abstractmethod
from typing import Any


class BaseConnector(ABC):
    @abstractmethod
    def test_connection(self) -> dict[str, Any]:
        raise NotImplementedError
