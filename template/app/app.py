import reflex as rx
from appkit_commons.middleware import (
    ForceHTTPSMiddleware,
    SecurityHeadersMiddleware,
    trusted_proxy_hosts_from_env,
)
from appkit_user.authentication import add_session_guard, install_session_filter
from appkit_user.authentication.pages import (  # noqa: F401
    azure_oauth_callback_page,
    github_oauth_callback_page,
)
from appkit_user.authentication.templates import authenticated_page
from appkit_user.user_management.components.user_profile import user_profile_view
from appkit_user.user_management.pages import (
    create_login_page,
    create_password_reset_confirm_page,
    create_password_reset_request_page,
    create_welcome_page,
)
from starlette.types import ASGIApp

from app.components.templates import app_layout, public_layout
from app.pages.users import users_page  # noqa: F401
from app.styles import base_style, base_stylesheets

create_login_page(public_layout)
create_password_reset_request_page(public_layout)
create_password_reset_confirm_page(public_layout)
# Users who wait for an admin to approve their account are sent here.
create_welcome_page(public_layout)


@authenticated_page(route="/profile", title="Profil", template=app_layout)
def profile_page() -> rx.Component:
    return user_profile_view(w="100%", maw="800px", p="2rem")


@authenticated_page(
    route="/index",
    title="ProjectKit",
    description="The ProjectKit Homepage",
    template=app_layout,
)
def index() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Welcome to ProjectKit!", size="9"),
            spacing="2",
            justify="center",
            margin_top="0",
        ),
    )


def add_https_middleware(asgi_app: ASGIApp) -> ASGIApp:
    """Correct the scheme behind the proxy and add the security response headers."""
    return ForceHTTPSMiddleware(
        SecurityHeadersMiddleware(asgi_app),
        trusted_hosts=trusted_proxy_hosts_from_env(),
    )


app = rx.App(
    stylesheets=base_stylesheets,
    style=base_style,  # ty: ignore[invalid-argument-type]  # reflex dynamic styling
    # The session guard sits inside the scheme correction, so it already sees the
    # corrected scheme when it issues a redirect.
    api_transformer=[add_session_guard, add_https_middleware],
)
install_session_filter(app)
