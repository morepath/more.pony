from __future__ import annotations

from typing import TYPE_CHECKING

import morepath
from pony.orm import TransactionError, db_session

if TYPE_CHECKING:
    from collections.abc import Callable


class App(morepath.App):
    pass


@App.setting_section(section="pony")
def get_pony_settings() -> dict[str, int | bool | list[type[TransactionError]]]:
    return {
        "allowed_exceptions": [],
        "immediate": False,
        "retry": 0,
        "retry_exceptions": [TransactionError],
        "serializable": False,
        "strict": False,
    }


@App.tween_factory(over=morepath.EXCVIEW)
def pony_tween_factory(
    app: App,
    handler: Callable[[morepath.Request], morepath.Response],
) -> Callable[[morepath.Request], morepath.Response]:
    @db_session(
        allowed_exceptions=app.settings.pony.allowed_exceptions,
        immediate=app.settings.pony.immediate,
        retry=app.settings.pony.retry,
        retry_exceptions=app.settings.pony.retry_exceptions,
        serializable=app.settings.pony.serializable,
        strict=app.settings.pony.strict,
    )
    def pony_tween(request: morepath.Request) -> morepath.Response:
        return handler(request)

    return pony_tween
