"""Tests for the integration options: notifications, language, push, filter mode."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.parcelapp.const import DOMAIN
from custom_components.parcelapp.coordinator import ParcelUpdateCoordinator
from custom_components.parcelapp.services import async_register_services

ADD_URL = "https://api.parcel.app/external/add-delivery/"
DELETE_URL = "https://web.parcelapp.net/delete-ajax.php"
EDIT_URL = "https://web.parcelapp.net/edit-ajax.php"
CARRIERS_URL = "https://api.parcel.app/external/supported_carriers.json"
DELIVERIES_URL = "https://api.parcel.app/external/deliveries/"


async def _setup(hass, options=None):
    """Register the services against an entry with the given options."""
    await async_setup_component(hass, "persistent_notification", {})
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"api_key": "test_api_key", "account_token": "test_account_token"},
        options=options or {},
    )
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
    )
    await async_register_services(hass)
    return device.id


async def _add(hass, device_id, **extra):
    await hass.services.async_call(
        DOMAIN,
        "add_parcel",
        {
            "device_id": device_id,
            "parcel_name": "Book",
            "tracking_number": "123456789012",
            "courier": "fedex",
            **extra,
        },
        blocking=True,
        return_response=True,
    )


NOTIFY = "custom_components.parcelapp.services.async_create_notification"


# ------------------------------------------------------- success notifications


@pytest.mark.asyncio
async def test_success_notification_shown_by_default(hass, aioclient_mock):
    """Without the option set, adding a parcel shows a notification as before."""
    aioclient_mock.post(ADD_URL, json={"success": True})
    device_id = await _setup(hass)

    with patch(NOTIFY, AsyncMock()) as notify:
        await _add(hass, device_id)

    notify.assert_awaited_once()
    assert notify.await_args.args[3] == "parcelapp_add_123456789012"


@pytest.mark.asyncio
async def test_success_notifications_off_for_add_edit_delete(hass, aioclient_mock):
    """With the option off, add, edit and delete create no notification."""
    aioclient_mock.post(ADD_URL, json={"success": True})
    aioclient_mock.post(DELETE_URL, text="OK")
    aioclient_mock.post(EDIT_URL, text="OK")
    device_id = await _setup(hass, {"success_notifications": False})

    with patch(NOTIFY, AsyncMock()) as notify:
        await _run_add_delete_edit(hass, device_id)

    notify.assert_not_awaited()


async def _run_add_delete_edit(hass, device_id):
    await _add(hass, device_id)
    await hass.services.async_call(
        DOMAIN,
        "delete_parcel",
        {"device_id": device_id, "tracking_number": "123456789012", "type": "fedex"},
        blocking=True,
        return_response=True,
    )
    await hass.services.async_call(
        DOMAIN,
        "edit_parcel",
        {
            "device_id": device_id,
            "parcel_name": "Book",
            "tracking_number": "123456789012",
            "courier": "fedex",
            "oldNumber": "123456789012",
            "oldType": "fedex",
        },
        blocking=True,
        return_response=True,
    )


# ---------------------------------------------------- language and push default


@pytest.mark.asyncio
async def test_default_language_and_push_from_options(hass, aioclient_mock):
    """A call without language or push uses the values from the options."""
    aioclient_mock.post(ADD_URL, json={"success": True})
    device_id = await _setup(
        hass, {"default_language": "de", "default_push_confirmation": True}
    )

    await _add(hass, device_id)

    payload = aioclient_mock.mock_calls[-1][2]
    assert payload["language"] == "de"
    assert payload["send_push_confirmation"] is True


@pytest.mark.asyncio
async def test_call_values_win_over_options(hass, aioclient_mock):
    """Language and push given in the call override the options."""
    aioclient_mock.post(ADD_URL, json={"success": True})
    device_id = await _setup(
        hass, {"default_language": "de", "default_push_confirmation": True}
    )

    await _add(hass, device_id, language="fr", send_push_confirmation=False)

    payload = aioclient_mock.mock_calls[-1][2]
    assert payload["language"] == "fr"
    assert payload["send_push_confirmation"] is False


@pytest.mark.asyncio
async def test_without_options_language_en_and_no_push(hass, aioclient_mock):
    """An entry saved before these options keeps the old defaults."""
    aioclient_mock.post(ADD_URL, json={"success": True})
    device_id = await _setup(hass)

    await _add(hass, device_id)

    payload = aioclient_mock.mock_calls[-1][2]
    assert payload["language"] == "en"
    assert payload["send_push_confirmation"] is False


# ----------------------------------------------------------------- filter mode


def _coordinator(hass, options):
    entry = AsyncMock()
    entry.data = {"api_key": "test_api_key"}
    entry.options = options
    entry.entry_id = f"test_filter_{options.get('filter_mode', 'none')}"
    entry.async_on_unload = Mock()
    coordinator = ParcelUpdateCoordinator(hass, entry)
    coordinator.session = async_get_clientsession(hass)
    return coordinator


def _recent_fixture():
    path = Path(__file__).parent / "fixtures" / "recent.json"
    with open(path) as file:
        return json.load(file)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ({}, "recent"),
        ({"filter_mode": "active"}, "active"),
        ({"filter_mode": "bogus"}, "recent"),
    ],
)
async def test_filter_mode_in_api_url(hass, aioclient_mock, options, expected):
    """The deliveries request uses the filter mode from the options."""
    aioclient_mock.get(CARRIERS_URL, json={"fedex": "Fedex"})
    aioclient_mock.get(
        f"{DELIVERIES_URL}?filter_mode={expected}", json=_recent_fixture()
    )

    coordinator = _coordinator(hass, options)
    await coordinator.async_refresh()

    assert coordinator.last_update_success
    assert coordinator.data["filter_mode"] == expected
    urls = [str(call[1]) for call in aioclient_mock.mock_calls]
    assert f"{DELIVERIES_URL}?filter_mode={expected}" in urls


@pytest.mark.asyncio
async def test_cache_from_other_filter_mode_is_not_reused(hass):
    """A fresh cache fetched with another filter mode does not skip the API."""
    coordinator = _coordinator(hass, {"filter_mode": "active"})
    fresh = {
        "utc_timestamp": __import__("datetime")
        .datetime.now()
        .strftime("%Y-%m-%d %H:%M:%S.%f"),
        "filter_mode": "recent",
        "deliveries": [],
    }
    coordinator._store.async_load = AsyncMock(return_value=fresh)

    await coordinator._async_setup()

    assert coordinator._skip_next_update is False


@pytest.mark.asyncio
async def test_cache_from_same_filter_mode_is_reused(hass):
    """A fresh cache from the same filter mode still skips the first call."""
    coordinator = _coordinator(hass, {})
    fresh = {
        "utc_timestamp": __import__("datetime")
        .datetime.now()
        .strftime("%Y-%m-%d %H:%M:%S.%f"),
        "deliveries": [],
    }
    coordinator._store.async_load = AsyncMock(return_value=fresh)

    await coordinator._async_setup()

    assert coordinator._skip_next_update is True


# ---------------------------------------------------------------- options flow


@pytest.mark.asyncio
async def test_options_flow_saves_new_options(hass):
    """The options form stores all new options."""
    entry = MockConfigEntry(
        domain=DOMAIN, data={"api_key": "test_api_key", "account_token": ""}
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "api_key": "test_api_key",
            "account_token": "",
            "update_interval_minutes": 5,
            "default_language": " DE ",
            "default_push_confirmation": True,
            "success_notifications": False,
            "filter_mode": "active",
        },
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["default_language"] == "de"
    assert entry.options["default_push_confirmation"] is True
    assert entry.options["success_notifications"] is False
    assert entry.options["filter_mode"] == "active"


@pytest.mark.asyncio
async def test_options_flow_rejects_bad_language(hass):
    """A language that is not a two-letter code re-shows the form."""
    entry = MockConfigEntry(
        domain=DOMAIN, data={"api_key": "test_api_key", "account_token": ""}
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"api_key": "test_api_key", "account_token": "", "default_language": "deu"},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"default_language": "invalid_language"}
    assert "default_language" not in entry.options
