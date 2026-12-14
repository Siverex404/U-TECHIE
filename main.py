import logging

from utechie import config
from utechie.bot import UTechie


def main() -> None:
    missing = [name for name in ("DISCORD_TOKEN", "GROQ_API_KEY") if not getattr(config, name)]
    if missing:
        raise SystemExit(f"Faltan variables de entorno: {', '.join(missing)} (ver .env.example)")
    # discord.py reconecta solo si se cae el gateway; run() solo termina por un error fatal
    UTechie().run(config.DISCORD_TOKEN, log_level=logging.INFO)


if __name__ == "__main__":
    main()
