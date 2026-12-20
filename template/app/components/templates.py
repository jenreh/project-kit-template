"""Page layouts of the app."""

from collections.abc import Callable

import appkit_mantine as mn
import reflex as rx

from app.components.navbar import app_navbar


def app_layout(content: rx.Component) -> rx.Component:
    """Layout of the signed-in pages: navigation on the left, content beside it."""
    return mn.app_shell(
        mn.app_shell.navbar(app_navbar()),
        mn.app_shell.main(content),
        navbar={"width": 250, "breakpoint": "sm"},
    )


def public_layout(
    *,
    route: str | None = None,
    title: str | None = None,
    on_load: rx.EventHandler | list[rx.EventHandler] | None = None,
) -> Callable[[Callable[[], rx.Component]], rx.Component]:
    """Page decorator for pages without a session, such as login."""

    def decorator(page_content: Callable[[], rx.Component]) -> rx.Component:
        @rx.page(route=route, title=title, on_load=on_load)
        def public_page() -> rx.Component:
            return mn.theme_wrapper(page_content())

        return public_page

    return decorator
