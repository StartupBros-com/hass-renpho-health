"""Config flow for Renpho Health integration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, MAJOR_VERSION, MINOR_VERSION

if TYPE_CHECKING:
    import probatio as vol
    from homeassistant.config_entries import ConfigFlowResult
elif (MAJOR_VERSION, MINOR_VERSION) >= (2026, 9):
    # Home Assistant 2026.9 and newer validate with probatio, which has voluptuous's API.
    import probatio as vol
else:
    # Older releases (the 2024.1.0 minimum) serialize forms with voluptuous only. Chosen by
    # version, not by whether probatio imports: another integration can install probatio
    # into an older Home Assistant's environment.
    import voluptuous as vol

from .api import RenphoAuthError, RenphoHealthApi
from .const import CONF_REFRESH_INTERVAL, DEFAULT_REFRESH_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): str,
        vol.Required(CONF_PASSWORD): str,
        vol.Optional(CONF_REFRESH_INTERVAL, default=DEFAULT_REFRESH_INTERVAL): vol.All(
            vol.Coerce(int), vol.Range(min=300, max=86400)
        ),
    }
)


class RenphoHealthConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Renpho Health."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_EMAIL].lower())
            self._abort_if_unique_id_configured()

            api = RenphoHealthApi(user_input[CONF_EMAIL], user_input[CONF_PASSWORD])
            try:
                if await api.validate_credentials():
                    return self.async_create_entry(
                        title=user_input[CONF_EMAIL],
                        data=user_input,
                    )
                errors["base"] = "invalid_auth"
            except RenphoAuthError:
                errors["base"] = "invalid_auth"
            except Exception:  # noqa: BLE001 - sanitize all payload-bearing failures at this boundary.
                _LOGGER.error("Unexpected error during authentication")
                errors["base"] = "unknown"
            finally:
                await api.close()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
