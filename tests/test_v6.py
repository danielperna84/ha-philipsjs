import haphilipsjs
import pytest
import httpx
import respx
import json
from unittest.mock import patch
from typing import Dict, NamedTuple, cast

from haphilipsjs.data.v6 import (
    AMBILIGHT,
    ACTIVITIES_TV,
    AMBILIGHT_CURRENT_CONFIGURATION,
    AMBILIGHT_SUPPORTED_STYLES,
    AMBILIGHT_SUPPORTED_STYLES_EXTENDED,
    APPLICATIONS,
    CHANNELDB_TV_ANDROID,
    CHANNELDB_TV_SAPHI,
    CHANNELDB_TV_CHANNELLISTS_ALL,
    CHANNELDB_TV_FAVORITELISTS_ALLTER,
    CHANNELDB_TV_FAVORITELISTS_1,
    ACTIVITIES_CURRENT,
    CONTEXT,
    MENUITEMS_SETTINGS_STRUCTURE,
    MENUITEMS_SETTINGS_CURRENT,
    POWERSTATE,
    SYSTEM_ANDROID_DECRYPTED,
    SYSTEM_ANDROID_ENCRYPTED,
    SYSTEM_SAPHI_DECRYPTED,
    SYSTEM_SAPHI_ENCRYPTED,
    VOLUME,
    SCREENSTATE,
    HUELAMPPOWER,
    RECORDINGS_LIST,
    PAIR_REQUEST_DEVICE,
    PAIR_REQUEST_SAPHI,
    PAIR_REQUEST_ANDROID,
    PAIR_RESPONSE,
)
from haphilipsjs.typing import StringsRequest, Strings

MOCK_ANDROID_SOURCES = {
    "content://android.media.tv/channel": {"name": "Watch TV"},
    "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW5": {
        "name": "HDMI 1"
    },
    "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW6": {
        "name": "HDMI 2"
    },
    "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW7": {
        "name": "HDMI 3"
    },
    "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW8": {
        "name": "HDMI 4"
    },
}

MOCK_SAPHI_SOURCES = {}


class Param(NamedTuple):
    type: str
    base: str


@pytest.fixture(params=["android", "saphi"], name="param")
async def param_fixture(request):
    if request.param == "android":
        return Param(request.param, "https://127.0.0.1:1926/6")
    elif request.param == "saphi":
        return Param(request.param, "http://127.0.0.1:1925/6")
    else:
        raise Exception


@pytest.fixture
async def client_mock(param: Param):
    with respx.mock:
        if param.type == "android":
            respx.get(f"{param.base}/system").respond(
                json=cast(Dict, SYSTEM_ANDROID_ENCRYPTED)
            )
            respx.get("http://127.0.0.1:1925/6/system").respond(
                json={}
            )
            respx.get(f"{param.base}/channeldb/tv").respond(
                json=cast(Dict, CHANNELDB_TV_ANDROID)
            )
        elif param.type == "saphi":
            respx.get(f"{param.base}/system").respond(
                json=cast(Dict, SYSTEM_SAPHI_ENCRYPTED)
            )
            respx.get(f"{param.base}/channeldb/tv").respond(
                json=cast(Dict, CHANNELDB_TV_SAPHI)
            )
        else:
            raise Exception

        respx.get(f"{param.base}/channeldb/tv/channelLists/all").respond(
            json=cast(Dict, CHANNELDB_TV_CHANNELLISTS_ALL)
        )

        respx.get(f"{param.base}/channeldb/tv/favoriteLists/allter").respond(
            json=cast(Dict, CHANNELDB_TV_FAVORITELISTS_ALLTER)
        )

        respx.get(f"{param.base}/channeldb/tv/favoriteLists/1").respond(
            json=cast(Dict, CHANNELDB_TV_FAVORITELISTS_1)
        )

        respx.get(f"{param.base}/activities/current").respond(
            json=cast(Dict, ACTIVITIES_CURRENT)
        )
        respx.get(f"{param.base}/activities/tv").respond(json=cast(Dict, ACTIVITIES_TV[param.type]))
        respx.get(f"{param.base}/applications").respond(json=cast(Dict, APPLICATIONS))
        respx.get(f"{param.base}/powerstate").respond(json=POWERSTATE)
        respx.get(f"{param.base}/screenstate").respond(json=SCREENSTATE)
        respx.get(f"{param.base}/context").respond(json=cast(Dict, CONTEXT))
        respx.get(f"{param.base}/audio/volume").respond(json=VOLUME)
        respx.get(f"{param.base}/ambilight/mode").respond(json=AMBILIGHT["mode"])
        respx.get(f"{param.base}/ambilight/topology").respond(
            json=AMBILIGHT["topology"]
        )
        respx.get(f"{param.base}/ambilight/measured").respond(
            json=AMBILIGHT["measured"]
        )
        respx.get(f"{param.base}/ambilight/processed").respond(
            json=AMBILIGHT["processed"]
        )
        respx.get(f"{param.base}/ambilight/cached").respond(json=AMBILIGHT["cached"])
        respx.get(f"{param.base}/ambilight/power").respond(json={"power": "On"})
        respx.get(f"{param.base}/ambilight/supportedstyles").respond(
            json=cast(Dict, AMBILIGHT_SUPPORTED_STYLES)
        )
        respx.get(f"{param.base}/ambilight/currentconfiguration").respond(
            json=cast(Dict, AMBILIGHT_CURRENT_CONFIGURATION)
        )
        respx.get(f"{param.base}/HueLamp/power").respond(json=HUELAMPPOWER)
        respx.get(f"{param.base}/menuitems/settings/structure").respond(
            json=cast(Dict, MENUITEMS_SETTINGS_STRUCTURE)
        )
        respx.post(f"{param.base}/menuitems/settings/current").respond(
            json=cast(Dict, MENUITEMS_SETTINGS_CURRENT)
        )
        if param.type == "android":
            client = haphilipsjs.PhilipsTV(
                "127.0.0.1", api_version=6, secured_transport=True
            )
        elif param.type == "saphi":
            client = haphilipsjs.PhilipsTV(
                "127.0.0.1", api_version=6, secured_transport=False
            )
        else:
            raise Exception
        respx.get(f"{param.base}/recordings/list").respond(
            json=RECORDINGS_LIST
        )

        yield client
        await client.aclose()


async def test_basic_data(client_mock, param: Param):
    """Test for basic data"""
    await client_mock.update()
    assert client_mock.on == True

    if param.type == "android":
        assert client_mock.system == SYSTEM_ANDROID_DECRYPTED
        assert client_mock.sources == MOCK_ANDROID_SOURCES
        assert client_mock.applications == {
            app["id"]: app for app in APPLICATIONS["applications"] if "id" in app
        }
        assert (
            client_mock.application_id
            == "org.droidtv.nettv.market.MarketMainActivity-org.droidtv.nettv.market"
        )
        assert client_mock.quirk_ambilight_mode_ignored == True
        assert client_mock.os_type == "MSAF_2019_P"

        assert client_mock.channel_list_id == "1"
        assert client_mock.channels_current == [
            {"ccid": 1649, "preset": "1"}
        ]

    elif param.type == "saphi":
        assert client_mock.system == SYSTEM_SAPHI_DECRYPTED
        assert client_mock.sources == MOCK_SAPHI_SOURCES
        assert client_mock.applications == {}
        assert client_mock.application_id == None
        assert client_mock.quirk_ambilight_mode_ignored == True
        assert client_mock.os_type == "Linux"

        assert client_mock.channel_list_id == "all"
        assert client_mock.channels_current == list(client_mock.channels.values())


    assert client_mock.channels == {
        "1648": {"ccid": 1648, "preset": "1", "name": "Irdeto scrambled"},
        "1649": {"ccid": 1649, "preset": "2"},
    }
    assert client_mock.powerstate == POWERSTATE["powerstate"]
    assert client_mock.screenstate == SCREENSTATE["screenstate"]
    assert client_mock.huelamp_power == HUELAMPPOWER["power"]


async def test_current_channel_none(client_mock, param):
    await client_mock.update()
    assert client_mock.channel_id == "1648"

    respx.get(f"{param.base}/activities/tv").respond(json={})
    await client_mock.update()
    assert client_mock.channel_id == None


async def test_get_channel_name(client_mock):
    """Verify that we can translate channel id to name"""
    await client_mock.update()
    assert await client_mock.getChannelName("1648") == "Irdeto scrambled"
    assert await client_mock.getChannelName("balha") == None


async def test_set_source(client_mock, param):
    """Verify that we can translate channel id to name"""
    await client_mock.update()

    if param.type == "android":
        route = respx.post(f"{param.base}/activities/launch").respond(json={})
        assert await client_mock.setSource(
            "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW5"
        )
        assert json.loads(route.calls[0].request.content) == {
            "intent": {
                "extras": {
                    "uri": "content://android.media.tv/passthrough/com.mediatek.tvinput%2F.hdmi.HDMIInputService%2FHW5"
                },
                "action": "org.droidtv.playtv.SELECTURI",
                "component": {
                    "packageName": "org.droidtv.playtv",
                    "className": "org.droidtv.playtv.PlayTvActivity",
                },
            }
        }
    elif param.type == "saphi":
        assert await client_mock.setSource("a") == False


async def test_timeout(client_mock, param):
    """Test that connect timeouts trigger tv to be considered off"""
    await client_mock.update()
    assert client_mock.on == True
    respx.get(f"{param.base}/audio/volume").mock(side_effect=httpx.ConnectTimeout)

    await client_mock.update()
    assert client_mock.on == False

    respx.get(f"{param.base}/audio/volume").respond(json=VOLUME)

    await client_mock.update()
    assert client_mock.on == True


async def test_volume(client_mock, param: Param):
    respx.get(f"{param.base}/audio/volume").respond(
        json={"muted": True, "current": 30, "min": 0, "max": 60}
    )

    await client_mock.update()
    assert client_mock.volume == 0.5
    assert client_mock.muted == True

    respx.get(f"{param.base}/audio/volume").respond(
        json={"muted": False, "current": 60, "min": 0, "max": 60}
    )

    await client_mock.update()
    assert client_mock.volume == 1.0
    assert client_mock.muted == False

    respx.get(f"{param.base}/audio/volume").respond(
        json={"muted": False, "current": 0, "min": 0, "max": 60}
    )

    await client_mock.update()
    assert client_mock.volume == 0.0
    assert client_mock.muted == False


async def test_set_volume(client_mock, param: Param):
    await client_mock.update()
    respx.post(f"{param.base}/audio/volume").respond(json={})

    await client_mock.setVolume(0.5)

    assert respx.calls[-1].request.url == f"{param.base}/audio/volume"
    assert json.loads(respx.calls[-1].request.content) == {
        "muted": False,
        "current": 30,
    }

    await client_mock.setVolume(1.0, True)

    assert json.loads(respx.calls[-1].request.content) == {
        "muted": True,
        "current": 60,
    }

    await client_mock.setVolume(0.0, True)

    assert json.loads(respx.calls[-1].request.content) == {
        "muted": True,
        "current": 0,
    }

    await client_mock.setVolume(None, True)

    assert json.loads(respx.calls[-1].request.content) == {
        "muted": True,
    }


async def test_set_channel(client_mock, param: Param):
    respx.post(f"{param.base}/activities/tv").respond(json={})

    await client_mock.setChannel(1649)

    assert respx.calls[-1].request.url == f"{param.base}/activities/tv"
    assert json.loads(respx.calls[-1].request.content) == {
        "channelList": {"id": "all"},
        "channel": {"ccid": 1649},
    }


async def test_send_key(client_mock, param: Param):
    respx.post(f"{param.base}/input/key").respond(json={})

    await client_mock.update()
    await client_mock.sendKey("Standby")

    assert respx.calls[-1].request.url == f"{param.base}/input/key"
    assert json.loads(respx.calls[-1].request.content) == {
        "key": "Standby",
    }

    assert client_mock.audio_volume["muted"] == False
    await client_mock.sendKey("Mute")
    assert client_mock.audio_volume["muted"] == True

    assert client_mock.audio_volume["current"] == 18
    await client_mock.sendKey("VolumeUp")
    assert client_mock.audio_volume["current"] == 19
    await client_mock.sendKey("VolumeDown")
    assert client_mock.audio_volume["current"] == 18


async def test_send_key_off(client_mock, param: Param):
    respx.post(f"{param.base}/input/key").mock(side_effect=httpx.ConnectTimeout)

    with pytest.raises(haphilipsjs.ConnectionFailure):
        await client_mock.sendKey("Standby")


async def test_send_key_retry(client_mock, param: Param):
    route = respx.post(f"{param.base}/input/key").mock(side_effect=httpx.RemoteProtocolError)

    with pytest.raises(haphilipsjs.ProtocolFailure):
        await client_mock.sendKey("Standby")

    assert route.call_count == 2


@pytest.mark.parametrize("status_code", [403, 404])
async def test_dead_endpoint_skip(client_mock, param: Param, status_code):
    """Endpoints returning 403/404 are cached as dead and not re-requested."""
    path = "recordings/list"
    route = respx.get(f"{param.base}/{path}").respond(status_code=status_code)

    key = (client_mock.protocol, path)
    assert key not in client_mock._dead_endpoints
    assert await client_mock.getReq(path) is None
    assert key in client_mock._dead_endpoints
    assert route.call_count == 1

    # Second call should short-circuit without hitting the network.
    assert await client_mock.getReq(path) is None
    assert route.call_count == 1


async def test_dead_endpoints_reset_on_off_to_on(client_mock, param: Param):
    """update() clears the dead-endpoint cache on the off-to-on transition."""
    assert await client_mock.update() is True
    assert client_mock.on is True

    respx.get(f"{param.base}/some/dead").respond(status_code=404)
    assert await client_mock.getReq("some/dead") is None
    assert (client_mock.protocol, "some/dead") in client_mock._dead_endpoints

    # Simulate the TV becoming unreachable (a ConnectionFailure would normally
    # cause this transition; we set it directly to keep the test focused).
    client_mock.on = False

    assert await client_mock.update() is True
    assert (client_mock.protocol, "some/dead") not in client_mock._dead_endpoints


@pytest.mark.parametrize("status_code", [403, 404])
async def test_dead_endpoint_is_per_protocol(status_code):
    """A 403/404 over http must not stop getSystem() from trying https."""
    with respx.mock:
        http_route = respx.get("http://127.0.0.1:1925/6/system").respond(
            status_code=status_code
        )
        https_route = respx.get("https://127.0.0.1:1926/6/system").respond(
            json=cast(Dict, SYSTEM_ANDROID_ENCRYPTED)
        )
        client = haphilipsjs.PhilipsTV(
            "127.0.0.1", api_version=6, secured_transport=False
        )

        await client.getSystem()

        assert http_route.call_count == 1
        assert https_route.call_count == 1
        assert client.system == SYSTEM_ANDROID_DECRYPTED
        assert ("http", "system") in client._dead_endpoints
        assert ("https", "system") not in client._dead_endpoints

        # The http endpoint stays cached as dead; https is still served.
        await client.getSystem()
        assert http_route.call_count == 1
        assert https_route.call_count == 2
        assert client.system == SYSTEM_ANDROID_DECRYPTED


async def test_ambilight_mode(client_mock, param):
    await client_mock.getSystem()

    respx.post(f"{param.base}/ambilight/mode").respond(json={})
    await client_mock.setAmbilightMode("internal")

    # The fixture's GET /ambilight/mode returns {"current": "internal"}, so even
    # on quirked devices the post-POST check sees the mode flipped cleanly and
    # does NOT fire the internal_invalid workaround.
    mode_posts = [
        c for c in respx.calls
        if c.request.method == "POST"
        and str(c.request.url) == f"{param.base}/ambilight/mode"
    ]
    sent_bodies = [json.loads(c.request.content) for c in mode_posts]
    assert {"current": "internal"} in sent_bodies
    assert {"current": "internal_invalid"} not in sent_bodies

    assert await client_mock.getAmbilightMode()
    assert client_mock.ambilight_mode == "internal"

    assert await client_mock.setAmbilightMode("manual")
    assert client_mock.ambilight_mode == "manual"

    if client_mock.quirk_ambilight_mode_ignored:
        assert await client_mock.getAmbilightMode()
        assert client_mock.ambilight_mode == "manual"

    assert await client_mock.setAmbilightMode("interal")
    assert await client_mock.getAmbilightMode()


async def test_ambilight_mode_workaround_triggered(client_mock, param: Param):
    """When the quirk is active and POST mode=internal does not actually flip
    the mode (GET still reports the previous value), the library follows up
    with mode=internal_invalid as a workaround."""
    await client_mock.getSystem()

    if not client_mock.quirk_ambilight_mode_ignored:
        pytest.skip("Workaround only runs when quirk_ambilight_mode_ignored is True")

    respx.post(f"{param.base}/ambilight/mode").respond(json={})
    # Simulate the firmware-bug case: POST is silently rejected, GET reflects
    # the unchanged mode.
    respx.get(f"{param.base}/ambilight/mode").respond(json={"current": "lounge"})

    await client_mock.setAmbilightMode("internal")

    mode_posts = [
        c for c in respx.calls
        if c.request.method == "POST"
        and str(c.request.url) == f"{param.base}/ambilight/mode"
    ]
    sent_bodies = [json.loads(c.request.content) for c in mode_posts]
    assert {"current": "internal"} in sent_bodies
    assert {"current": "internal_invalid"} in sent_bodies


async def test_ambilight_power(client_mock, param):
    route = respx.post(f"{param.base}/ambilight/power").respond(json={})

    assert client_mock.ambilight_power == None
    await client_mock.update()
    await client_mock.getAmbilightPower()

    assert client_mock.ambilight_power == "On"

    await client_mock.setAmbilightPower("On")
    assert json.loads(route.calls[0].request.content) == {"power": "On"}

    await client_mock.setAmbilightPower("Off")
    assert json.loads(route.calls[1].request.content) == {"power": "Off"}
    assert client_mock.ambilight_power == "Off"


async def test_ambilight_off_via_currentconfiguration(client_mock, param):
    """Setting the configuration to OFF on quirked firmware darkens the LEDs by
    writing zero cached pixels only when its OFF readback was rejected."""
    await client_mock.getSystem()
    if not client_mock.quirk_ambilight_mode_ignored:
        pytest.skip("Workaround only runs when quirk_ambilight_mode_ignored is True")

    await client_mock.getAmbilightCached()
    assert client_mock.ambilight_cached_off is not None

    config_route = respx.post(
        f"{param.base}/ambilight/currentconfiguration"
    ).respond(json={})
    mode_route = respx.post(f"{param.base}/ambilight/mode").respond(json={})
    cached_route = respx.post(f"{param.base}/ambilight/cached").respond(json={})

    await client_mock.setAmbilightCurrentConfiguration(
        {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    )

    # The OFF configuration is posted as usual...
    assert json.loads(config_route.calls.last.request.content)["styleName"] == "OFF"
    # ...then read back. The default fixture reports FOLLOW_VIDEO, so the
    # fallback is needed on this simulated firmware.
    assert any(
        call.request.method == "GET"
        and call.request.url.path == "/6/ambilight/currentconfiguration"
        for call in respx.calls
    )
    # ...the quirk switches to expert mode...
    assert json.loads(mode_route.calls.last.request.content) == {"current": "expert"}
    # ...and brackets that switch with two zeroed cached writes.
    assert cached_route.call_count == 2
    # Order: configuration -> cached -> mode -> cached.
    quirk_paths = [
        call.request.url.path
        for call in respx.calls
        if call.request.url.path.startswith("/6/ambilight/")
        and call.request.method == "POST"
    ]
    assert quirk_paths == [
        "/6/ambilight/currentconfiguration",
        "/6/ambilight/cached",
        "/6/ambilight/mode",
        "/6/ambilight/cached",
    ]
    # Both cached writes carry the zeroed layout.
    for cached_call in cached_route.calls:
        cached_body = json.loads(cached_call.request.content)
        assert cached_body == client_mock.ambilight_cached_off
        assert all(
            px == {"r": 0, "g": 0, "b": 0}
            for sides in cached_body.values()
            for pixels in sides.values()
            for px in pixels.values()
        )
    assert client_mock._ambilight_cached_off_active is True


async def test_ambilight_off_skips_cached_workaround_when_confirmed(
    client_mock, param
):
    """A TV that confirms OFF keeps its native off state without expert mode."""
    await client_mock.getSystem()
    if not client_mock.quirk_ambilight_mode_ignored:
        pytest.skip("Workaround only runs when quirk_ambilight_mode_ignored is True")

    await client_mock.getAmbilightCached()
    client_mock.ambilight_off_settle_delays = (0,)
    off = {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    config_route = respx.post(
        f"{param.base}/ambilight/currentconfiguration"
    ).respond(json={})
    readback_route = respx.get(
        f"{param.base}/ambilight/currentconfiguration"
    ).respond(json=off)
    respx.get(f"{param.base}/ambilight/processed").respond(
        json=haphilipsjs._build_ambilight_off(AMBILIGHT["processed"])
    )
    mode_route = respx.post(f"{param.base}/ambilight/mode").respond(json={})
    cached_route = respx.post(f"{param.base}/ambilight/cached").respond(json={})

    await client_mock.setAmbilightCurrentConfiguration(off)

    assert config_route.call_count == 1
    assert readback_route.call_count == 1
    assert mode_route.call_count == 0
    assert cached_route.call_count == 0
    assert client_mock.ambilight_current_configuration == off
    assert client_mock._ambilight_cached_off_active is False


async def test_ambilight_off_confirmed_but_still_lit_uses_cached_workaround(
    client_mock, param
):
    """Firmware that reads back OFF while the LEDs stay lit (TPM191E, core
    issue 178589) still gets the cached-pixel fallback."""
    await client_mock.getSystem()
    if not client_mock.quirk_ambilight_mode_ignored:
        pytest.skip("Workaround only runs when quirk_ambilight_mode_ignored is True")

    await client_mock.getAmbilightCached()
    client_mock.ambilight_off_settle_delays = (0, 0)
    off = {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    respx.post(f"{param.base}/ambilight/currentconfiguration").respond(json={})
    respx.get(f"{param.base}/ambilight/currentconfiguration").respond(json=off)
    processed_route = respx.get(f"{param.base}/ambilight/processed").respond(
        json=AMBILIGHT["processed"]
    )
    mode_route = respx.post(f"{param.base}/ambilight/mode").respond(json={})
    cached_route = respx.post(f"{param.base}/ambilight/cached").respond(json={})

    await client_mock.setAmbilightCurrentConfiguration(off)

    assert processed_route.call_count == 2
    assert json.loads(mode_route.calls.last.request.content) == {"current": "expert"}
    assert cached_route.call_count == 2
    assert client_mock._ambilight_cached_off_active is True


async def test_ambilight_off_fade_out_is_not_mistaken_for_lit(client_mock, param):
    """Pixels that are still lit on the first check but dark on the next are a
    normal fade-out: no fallback."""
    await client_mock.getSystem()
    if not client_mock.quirk_ambilight_mode_ignored:
        pytest.skip("Workaround only runs when quirk_ambilight_mode_ignored is True")

    await client_mock.getAmbilightCached()
    client_mock.ambilight_off_settle_delays = (0, 0)
    off = {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    respx.post(f"{param.base}/ambilight/currentconfiguration").respond(json={})
    respx.get(f"{param.base}/ambilight/currentconfiguration").respond(json=off)
    respx.get(f"{param.base}/ambilight/processed").mock(
        side_effect=[
            httpx.Response(200, json=AMBILIGHT["processed"]),
            httpx.Response(
                200, json=haphilipsjs._build_ambilight_off(AMBILIGHT["processed"])
            ),
        ]
    )
    mode_route = respx.post(f"{param.base}/ambilight/mode").respond(json={})
    cached_route = respx.post(f"{param.base}/ambilight/cached").respond(json={})

    await client_mock.setAmbilightCurrentConfiguration(off)

    assert mode_route.call_count == 0
    assert cached_route.call_count == 0
    assert client_mock._ambilight_cached_off_active is False


async def test_ambilight_off_state_survives_follow_app_poll(client_mock, param):
    """A misleading FOLLOW_VIDEO poll stays logically off while pixels are black."""
    await client_mock.getSystem()
    await client_mock.getAmbilightCached()

    respx.post(f"{param.base}/ambilight/currentconfiguration").respond(json={})
    respx.post(f"{param.base}/ambilight/mode").respond(json={})
    respx.post(f"{param.base}/ambilight/cached").respond(json={})

    off = {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    await client_mock.setAmbilightCurrentConfiguration(off)

    follow_app = {
        "styleName": "FOLLOW_VIDEO",
        "isExpert": True,
        "menuSetting": None,
    }
    respx.get(f"{param.base}/ambilight/currentconfiguration").respond(
        json=follow_app
    )
    respx.get(f"{param.base}/ambilight/processed").respond(
        json=client_mock.ambilight_cached_off
    )

    assert await client_mock.getAmbilightCurrentConfiguration() == off
    assert client_mock.ambilight_current_configuration == off
    assert client_mock._ambilight_cached_off_active is True

    respx.get(f"{param.base}/ambilight/processed").respond(
        json=AMBILIGHT["processed"]
    )
    assert await client_mock.getAmbilightCurrentConfiguration() == follow_app
    assert client_mock.ambilight_current_configuration == follow_app
    assert client_mock._ambilight_cached_off_active is False


async def test_black_follow_video_without_cached_off_stays_on(client_mock, param):
    """Black rendered video is not off unless the cached-OFF workaround ran."""
    await client_mock.getSystem()
    follow_video = {
        "styleName": "FOLLOW_VIDEO",
        "isExpert": True,
        "menuSetting": None,
    }
    respx.get(f"{param.base}/ambilight/currentconfiguration").respond(
        json=follow_video
    )
    processed_route = respx.get(f"{param.base}/ambilight/processed").respond(
        json=haphilipsjs._build_ambilight_off(AMBILIGHT["processed"])
    )

    assert await client_mock.getAmbilightCurrentConfiguration() == follow_video
    assert client_mock.ambilight_current_configuration == follow_video
    assert processed_route.call_count == 0


async def test_new_configuration_clears_cached_off_state(client_mock, param):
    """A later effect command clears the library-owned logical OFF state."""
    await client_mock.getSystem()
    await client_mock.getAmbilightCached()

    respx.post(f"{param.base}/ambilight/currentconfiguration").respond(json={})
    respx.post(f"{param.base}/ambilight/mode").respond(json={})
    respx.post(f"{param.base}/ambilight/cached").respond(json={})

    await client_mock.setAmbilightCurrentConfiguration(
        {"styleName": "OFF", "isExpert": False, "menuSetting": ""}
    )
    assert client_mock._ambilight_cached_off_active is True

    follow_video = {
        "styleName": "FOLLOW_VIDEO",
        "isExpert": False,
        "menuSetting": "STANDARD",
    }
    await client_mock.setAmbilightCurrentConfiguration(follow_video)
    assert client_mock.ambilight_current_configuration == follow_video
    assert client_mock._ambilight_cached_off_active is False


def test_build_ambilight_off_skips_empty_sides_all_layers():
    """Empty sides are dropped, every remaining pixel zeroed, across all layers."""
    cached = {
        "layer1": {
            "left": {"0": {"r": 5, "g": 6, "b": 7}},
            "top": {},
            "right": {"0": {"r": 1, "g": 2, "b": 3}, "1": {"r": 9, "g": 9, "b": 9}},
            "bottom": {},
        },
        "layer2": {
            "top": {"0": {"r": 4, "g": 4, "b": 4}},
        },
    }
    assert haphilipsjs._build_ambilight_off(cached) == {
        "layer1": {
            "left": {"0": {"r": 0, "g": 0, "b": 0}},
            "right": {"0": {"r": 0, "g": 0, "b": 0}, "1": {"r": 0, "g": 0, "b": 0}},
        },
        "layer2": {"top": {"0": {"r": 0, "g": 0, "b": 0}}},
    }


def test_build_ambilight_off_none_without_usable_layout():
    """No cached data, or only empty sides, yields None."""
    assert haphilipsjs._build_ambilight_off(None) is None
    assert haphilipsjs._build_ambilight_off({}) is None
    assert haphilipsjs._build_ambilight_off({"layer1": {"top": {}, "bottom": {}}}) is None


def test_ambilight_styles_menu_family():
    """os_type maps to the correct menuSettings fallback family."""
    assert haphilipsjs._ambilight_styles_menu_family("MSAF_2019_P") == "MSAF"
    assert haphilipsjs._ambilight_styles_menu_family("Linux") == "Linux"
    assert haphilipsjs._ambilight_styles_menu_family(None) is None
    assert haphilipsjs._ambilight_styles_menu_family("") is None
    assert haphilipsjs._ambilight_styles_menu_family("Tizen") is None


async def test_ambilight_topology(client_mock):
    assert await client_mock.getAmbilightTopology() == AMBILIGHT["topology"]


async def test_ambilight_measured(client_mock):
    assert await client_mock.getAmbilightMeasured() == AMBILIGHT["measured"]


async def test_ambilight_processed(client_mock):
    assert await client_mock.getAmbilightProcessed() == AMBILIGHT["processed"]


async def test_ambilight_cached(client_mock, param: Param):
    assert await client_mock.getAmbilightCached() == AMBILIGHT["cached"]

    respx.post(f"{param.base}/ambilight/cached").respond(json={})

    data = {"r": 100, "g": 210, "b": 30}

    await client_mock.setAmbilightCached(data)

    assert respx.calls[-2].request.url == f"{param.base}/ambilight/cached"

    assert respx.calls[-2].request.url == f"{param.base}/ambilight/cached"
    assert json.loads(respx.calls[-2].request.content) == data


async def test_ambilight_modes(client_mock, param):
    await client_mock.getSystem()
    if param.type == "android":
        assert client_mock.ambilight_modes == ["internal", "manual", "expert", "lounge"]
    elif param.type == "saphi":
        assert client_mock.ambilight_modes == ["internal", "manual", "expert"]


async def test_ambilight_current_configuration(client_mock, param):
    respx.post(f"{param.base}/ambilight/currentconfiguration").respond(json={})

    await client_mock.getSystem()
    await client_mock.getAmbilightCurrentConfiguration()

    data = {
        "isExpert": False,
        "menuSetting": "STANDARD",
        "stringValue": "Standard",
        "styleName": "FOLLOW_VIDEO",
    }

    assert client_mock.ambilight_current_configuration == data

    await client_mock.setAmbilightCurrentConfiguration(data)
    assert json.loads(respx.calls[-1].request.content) == data


async def test_ambilight_supported_stypes(client_mock, param):
    await client_mock.getSystem()
    await client_mock.getAmbilightSupportedStyles()
    assert client_mock.ambilight_styles == AMBILIGHT_SUPPORTED_STYLES_EXTENDED[param.type]


async def test_menu_items_current(client_mock: haphilipsjs.PhilipsTV, param):
    await client_mock.getSystem()

    MOCK_VALUE_1 = {
        "Nodeid": 2131230778,
        "Controllable": False,
        "Available": True,
        "string_id": "Inschakelen",
        "data": {
            "value": True
        }
    }
    MOCK_VALUE_2 = {
        "Nodeid": 2131230779,
        "Controllable": False,
        "Available": True,
        "string_id": "Inschakelen 2",
        "data": {
            "value": True
        }
    }

    route = respx.post(f"{param.base}/menuitems/settings/current")
    route.side_effect = [
        httpx.Response(
            status_code=200,
            json={
                "values": [{"value": MOCK_VALUE_1}],
                "version": 0
            }
        ),
        httpx.Response(
            status_code=200,
            json={
                "values": [{"value": MOCK_VALUE_2}],
                "version": 0
            }
        ),
    ]
 
    with patch.object(haphilipsjs, "MAXIMUM_ITEMS_IN_REQUEST", new=1):
        data = await client_mock.getMenuItemsSettingsCurrentValue([2131230778, 2131230779])
        if param.type == "android":
            assert data == {
                2131230778: MOCK_VALUE_1,
                2131230779: MOCK_VALUE_2,
            }
        elif param.type == "saphi":
            assert data == {
                2131230778: None,
                2131230779: None
            }

async def test_get_strings_cached(client_mock: haphilipsjs.PhilipsTV, param: Param):
    await client_mock.getSystem()
    assert client_mock.strings == {}

    with respx.mock as mock:
        def mock_strings(request: StringsRequest, response: Strings):
            return mock.post(f"{param.base}/strings", json=request).respond(json=cast(Dict, response))

        mock_strings({
                "strings": [{"string_id": "1"}, {"string_id": "2"}],
                "locale": {
                    "language": "",
                    "country": "",
                    "variant": "",
                }
            },
            {
                "translations": [
                    { "string_id": "1", "string_translation": "ONE"},
                    { "string_id": "2", "string_translation": "TWO"}
                ]
            }
        )

        res = await client_mock.getStringsCached(["1","2"])
        assert res == {"1": "ONE", "2": "TWO"}
        assert client_mock.strings == {"1": "ONE", "2": "TWO"}

        mock_strings({
                "strings": [{"string_id": "3"}, {"string_id": "4"}],
                "locale": {
                    "language": "",
                    "country": "",
                    "variant": "",
                },
            },
            {
                "translations": [
                    { "string_id": "3", "string_translation": "THREE"},
                    { "string_id": "4", "string_translation": "FOUR"}
                ]
            }
        )

        res = await client_mock.getStringsCached(["1","3","4"])
        assert res == {"1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR"}
        assert client_mock.strings == {"1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR"}


async def test_buggy_json():
    assert haphilipsjs.decode_xtv_json("") == {}
    assert haphilipsjs.decode_xtv_json("}") == {}
    assert haphilipsjs.decode_xtv_json("Context Service not started") == {}
    assert haphilipsjs.decode_xtv_json('{,"a":{}}') == {"a": {}}
    assert haphilipsjs.decode_xtv_json('{"a":{},}') == {"a": {}}
    assert haphilipsjs.decode_xtv_json('{"a":{},,,"b":{}}') == {"a": {}, "b": {}}
    
    # Invalid data seen on TPN256E
    assert haphilipsjs.decode_xtv_json('{ "channelList": { "id": "version", "" } }') == {
        "channelList": { "id": "all", "version": "" }
    }

    with pytest.raises(haphilipsjs.NoneJsonData):
        haphilipsjs.decode_xtv_json("Plain text data")

async def test_get_recordings(client_mock):
    """Verify that we can read back selected recording values"""
    await client_mock.update()

    recording_ongoing = False
    recording_new = 0

    assert client_mock.recordings_list["version"] == "253.91"

    for rec in client_mock.recordings_list["recordings"]:
        if rec["RecordingId"] == 36:
            rec_time_planned = rec["StartTime"]
            rec_margin_start = rec["MarginStart"]
            rec_time = rec_time_planned - rec_margin_start
            assert rec_time == 1676833531
            assert rec["RecordingType"] == "RECORDING_ONGOING"
            assert rec["RecError"] == "REC_ERROR_NONE"
        
        if rec["RecordingType"] == "RECORDING_ONGOING":
                recording_ongoing = True

        if rec["RecordingType"] == "RECORDING_NEW":
            recording_new += 1

    assert recording_ongoing == True
    assert recording_new == 1

async def test_pair_request(client_mock: haphilipsjs.PhilipsTV, param: Param):
    await client_mock.update()

    if param.type == "android":
        post_json = PAIR_REQUEST_ANDROID
    elif param.type == "saphi":
        post_json = PAIR_REQUEST_SAPHI
    else:
        pytest.skip("Unknown pair data")

    device = post_json["device"]

    with respx.mock as mock:
        route = mock.post(f"{param.base}/pair/request")
        route.respond(
            json=cast(Dict, PAIR_RESPONSE)
        )
        data = await client_mock.pairRequest(
            app_id=device["app_id"],
            app_name=device["app_name"],
            device_name=device["device_name"],
            device_os=device["device_os"],
            type=device["type"],
            device_id = device["id"]
        )
        
        assert json.loads(route.calls.last.request.content) == post_json
        assert data == {
            "device": device,
            "auth_key": PAIR_RESPONSE["auth_key"],
            "timestamp": PAIR_RESPONSE["timestamp"],
        }


@pytest.mark.parametrize(
    ("system", "args", "result"),
    [
        (SYSTEM_ANDROID_DECRYPTED, ("menuitems", "Setup_Menu"), True),
        (SYSTEM_ANDROID_DECRYPTED, ("menuitems", "Unknown"), False),
        (SYSTEM_ANDROID_DECRYPTED, ("menuitems",), ["Setup_Menu"]),
        (None, ("menuitems", "Setup_Menu"), None),
    ],
)
def test_json_feature_supported(system, args, result):
    assert haphilipsjs.json_feature_supported(system, *args) == result
