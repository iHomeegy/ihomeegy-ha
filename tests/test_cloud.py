"""The 6-digit link code (0.2.0): reading it, swapping it with the cloud, and the flow that uses it."""
from __future__ import annotations

import base64
import json
from unittest.mock import AsyncMock, patch

import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ihomeegy.cloud import CloudUnreachable, CodeInvalid, CodeTooMany, as_code, redeem
from custom_components.ihomeegy.const import DOMAIN

UNIT = "0123456789abcdef"
INVITE = "ihome://join?d=" + base64.urlsafe_b64encode(json.dumps(
    {"v": 1, "k": "ab" * 32, "m": "hah1234567", "n": "Home Assistant", "b": "Owner",
     "u": [{"i": UNIT, "n": "Living room", "h": "192.168.1.20", "p": 8890}]}).encode()).decode().rstrip("=")


def test_as_code() -> None:
    assert as_code("482913") == "482913"
    assert as_code(" 482 913 ") == "482913"
    assert as_code("482-913") == "482913"
    assert as_code("٤٨٢٩١٣") == "482913"
    assert as_code("48291") is None
    assert as_code("4829134") is None
    assert as_code(INVITE) is None


async def _server(status: int, body: dict) -> TestServer:
    async def handler(request: web.Request) -> web.Response:
        got = await request.json()
        assert got == {"code": "482913"}
        return web.json_response(body, status=status)
    app = web.Application()
    app.router.add_post("/api/v1/ha/redeem", handler)
    srv = TestServer(app)
    await srv.start_server()
    return srv


async def test_redeem_answers() -> None:
    import pytest_socket  # noqa: PLC0415  (a local test server: Home Assistant's test plugin blocks sockets)

    pytest_socket.enable_socket()
    async with aiohttp.ClientSession() as session:
        srv = await _server(200, {"ok": True, "invite": INVITE})
        try:
            assert await redeem(session, "482913", url=str(srv.make_url("/api/v1/ha/redeem"))) == INVITE
        finally:
            await srv.close()
        for status, exc in ((404, CodeInvalid), (429, CodeTooMany), (500, CloudUnreachable)):
            srv = await _server(status, {"ok": False, "err": "x"})
            try:
                try:
                    await redeem(session, "482913", url=str(srv.make_url("/api/v1/ha/redeem")))
                except exc:
                    pass
                else:
                    raise AssertionError(f"{status} should raise {exc.__name__}")
            finally:
                await srv.close()
        try:
            await redeem(session, "482913", url="http://127.0.0.1:9/nothing", timeout=2)
        except CloudUnreachable:
            pass
        else:
            raise AssertionError("no server should be CloudUnreachable")


async def test_flow_with_a_code(hass: HomeAssistant) -> None:
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert r["type"] is FlowResultType.FORM
    with patch("custom_components.ihomeegy.config_flow.redeem", AsyncMock(side_effect=CodeInvalid())):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"invite": "482 913"})
    assert r["type"] is FlowResultType.FORM and r["errors"] == {"invite": "invalid_code"}
    with (
        patch("custom_components.ihomeegy.config_flow.redeem", AsyncMock(return_value=INVITE)) as red,
        patch("custom_components.ihomeegy.config_flow.claim", AsyncMock(return_value=None)) as cl,
        patch("custom_components.ihomeegy.async_setup_entry", return_value=True),
    ):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"invite": "482913"})
        await hass.async_block_till_done()
    assert red.await_args.args[1] == "482913"
    assert cl.await_args.args[0] == "192.168.1.20" and cl.await_args.args[2] == UNIT
    assert r["type"] is FlowResultType.CREATE_ENTRY and r["data"]["unit_id"] == UNIT


async def test_flow_cloud_down_says_so(hass: HomeAssistant) -> None:
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with patch("custom_components.ihomeegy.config_flow.redeem", AsyncMock(side_effect=CloudUnreachable("x"))):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"invite": "482913"})
    assert r["errors"] == {"invite": "cloud_unreachable"}


async def test_code_for_units_already_here_moves_them(hass: HomeAssistant) -> None:
    """Linked before 0.2.0 (or linked again): the code gives the existing entry the new key, and adds the new unit."""
    other = "fedcba9876543210"
    two = "ihome://join?d=" + base64.urlsafe_b64encode(json.dumps(
        {"v": 1, "k": "ab" * 32, "m": "hah1234567", "n": "Home Assistant", "b": "Owner",
         "u": [{"i": UNIT, "n": "Living room", "h": "", "p": 8890},
               {"i": other, "n": "Kitchen", "h": "192.168.1.21", "p": 8890}]}).encode()).decode().rstrip("=")
    old = MockConfigEntry(domain=DOMAIN, unique_id=UNIT, title="My living room",
                          data={"unit_id": UNIT, "key": "11" * 32, "host": "192.168.1.5", "port": 8890, "name": "My living room"})
    old.add_to_hass(hass)
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with (
        patch("custom_components.ihomeegy.config_flow.redeem", AsyncMock(return_value=two)),
        patch("custom_components.ihomeegy.config_flow.claim", AsyncMock(return_value=None)) as cl,
        patch("custom_components.ihomeegy.async_setup_entry", return_value=True),
    ):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"invite": "482913"})
        await hass.async_block_till_done()
    hosts = sorted(c.args[0] for c in cl.await_args_list)
    assert hosts == ["192.168.1.21", "192.168.1.5"]  # the unit already here is reached at its known address
    assert r["type"] is FlowResultType.CREATE_ENTRY and r["data"]["unit_id"] == other
    assert old.data["key"] != "11" * 32 and len(old.data["key"]) == 64
    assert old.data["name"] == "My living room" and old.data["host"] == "192.168.1.5"
    assert len(hass.config_entries.async_entries(DOMAIN)) == 2

    # only units already here: the flow ends saying so
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with (
        patch("custom_components.ihomeegy.config_flow.redeem", AsyncMock(return_value=INVITE)),
        patch("custom_components.ihomeegy.config_flow.claim", AsyncMock(return_value=None)),
        patch("custom_components.ihomeegy.async_setup_entry", return_value=True),
    ):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"invite": "123456"})
        await hass.async_block_till_done()
    assert r["type"] is FlowResultType.ABORT and r["reason"] == "relinked"
