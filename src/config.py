import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    database_url: str
    platform_base_url: str
    platform_api_key: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.environ["DATABASE_URL"],
            platform_base_url=os.environ.get(
                "PLATFORM_BASE_URL",
                "https://sslip.io",
            ),
            platform_api_key=os.environ["PLATFORM_API_KEY"],
        )
