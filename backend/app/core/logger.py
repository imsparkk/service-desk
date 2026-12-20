import sys

from loguru import logger

from backend.app.core.security import settings

logger.remove()

logger.add(
    sys.stdout,
    level=settings.LVL_FOR_LOGGER,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}:{function}:{line}</cyan> | "
        "<level>{message}</level>"
    ),
    colorize=True,
)