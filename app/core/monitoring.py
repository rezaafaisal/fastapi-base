import logging

from app.core.config import settings


def setup_monitoring() -> None:
    if not settings.GLITCHTIP_DSN:
        return

    import sentry_sdk
    from sentry_sdk.integrations.logging import LoggingIntegration

    sentry_sdk.init(
        dsn=settings.GLITCHTIP_DSN,
        environment=settings.ENVIRONMENT,
        traces_sample_rate=0.01,
        auto_session_tracking=False,
        enable_logs=True,
        integrations=[
            LoggingIntegration(
                level=logging.WARNING,
                event_level=logging.ERROR,
            ),
        ],
    )
