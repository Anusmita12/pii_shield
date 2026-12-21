"""`python -m indiapii_shield` prints the version and the active settings."""

from dataclasses import asdict

from indiapii_shield import __version__
from indiapii_shield.config import Settings


def main() -> None:
    settings = Settings.from_env()
    print(f"IndiaPII Shield {__version__}")
    for key, value in asdict(settings).items():
        print(f"  {key} = {value}")


if __name__ == "__main__":
    main()
