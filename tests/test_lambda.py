
import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "regza_lambda",
    ROOT / "lambda" / "lambda_function.py",
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TestLambda(unittest.TestCase):

    def setUp(self):
        env = patch.dict(
            os.environ,
            {"LWA_ALLOWED_USER_ID": "test-user"},
        )
        env.start()
        self.addCleanup(env.stop)

        auth = patch.object(
            module,
            "verify_lwa_token",
            return_value="test-user",
        )
        self.auth = auth.start()
        self.addCleanup(auth.stop)

        gateway = patch.object(
            module,
            "send_regza_command",
            return_value=True,
        )
        self.gateway = gateway.start()
        self.addCleanup(gateway.stop)

    def load_event(self, name):
        return json.loads(
            (ROOT / "tests" / (name + ".json"))
            .read_text(encoding="utf-8")
        )

    def invoke(self, name):
        return module.lambda_handler(
            self.load_event(name), None
        )

    def assert_error(self, result, error_type):
        self.assertEqual(
            result["event"]["header"]["name"],
            "ErrorResponse",
        )
        self.assertEqual(
            result["event"]["payload"]["type"],
            error_type,
        )

    def test_discover(self):
        result = self.invoke("discover")["event"]

        self.assertEqual(
            result["header"]["name"],
            "Discover.Response",
        )

        endpoint = result["payload"]["endpoints"][0]

        self.assertEqual(
            endpoint["endpointId"],
            "regza-55z700x",
        )
        self.assertEqual(
            endpoint["friendlyName"],
            "テレビ",
        )

        self.gateway.assert_not_called()

    def check_power(self, name, state, token, action):
        result = self.invoke(name)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )
        self.assertEqual(
            result["event"]["header"]["correlationToken"],
            token,
        )
        self.assertEqual(
            result["event"]["endpoint"]["endpointId"],
            "regza-55z700x",
        )
        self.assertEqual(
            result["context"]["properties"][0]["value"],
            state,
        )

        self.gateway.assert_called_once_with(action)

    def test_power_on(self):
        self.check_power(
            "power_on",
            "ON",
            "test-correlation-002",
            "power_on",
        )

    def test_power_off(self):
        self.check_power(
            "power_off",
            "OFF",
            "test-correlation-003",
            "power_off",
        )

    def test_missing_token(self):
        event = self.load_event("power_on")

        directive = event["directive"]
        directive["endpoint"].pop("scope", None)
        directive["payload"].pop("scope", None)

        self.auth.side_effect = ValueError(
            "Missing access token"
        )

        result = module.lambda_handler(event, None)

        self.assert_error(
            result,
            "INVALID_AUTHORIZATION_CREDENTIAL",
        )

        self.auth.assert_called_once_with(None)
        self.gateway.assert_not_called()

    def test_invalid_token(self):
        self.auth.side_effect = HTTPError(
            url="https://example.invalid/",
            code=400,
            msg="Bad Request",
            hdrs=None,
            fp=None,
        )

        result = self.invoke("power_on")

        self.assert_error(
            result,
            "INVALID_AUTHORIZATION_CREDENTIAL",
        )

        self.gateway.assert_not_called()

    def test_unauthorized_user(self):
        self.auth.return_value = "unauthorized-user"

        result = self.invoke("power_on")

        self.assert_error(
            result,
            "INSUFFICIENT_PERMISSIONS",
        )

        self.gateway.assert_not_called()

    def test_invalid_endpoint(self):
        event = self.load_event("power_on")

        event["directive"]["endpoint"]["endpointId"] = (
            "invalid-endpoint"
        )

        result = module.lambda_handler(event, None)

        self.assert_error(
            result,
            "NO_SUCH_ENDPOINT",
        )

        self.gateway.assert_not_called()

    def test_unsupported_directive(self):
        event = self.load_event("power_on")

        event["directive"]["header"]["name"] = (
            "UnknownCommand"
        )

        result = module.lambda_handler(event, None)

        self.assert_error(
            result,
            "INVALID_DIRECTIVE",
        )

        self.gateway.assert_not_called()

    def test_gateway_failure(self):
        self.gateway.return_value = False

        result = self.invoke("power_on")

        self.assert_error(
            result,
            "ENDPOINT_UNREACHABLE",
        )

        self.gateway.assert_called_once_with("power_on")

    def test_gateway_exception(self):
        self.gateway.side_effect = URLError(
            "Connection failed"
        )

        result = self.invoke("power_on")

        self.assert_error(
            result,
            "ENDPOINT_UNREACHABLE",
        )

        self.gateway.assert_called_once_with("power_on")


    def make_volume_event(self, delta):
        event = self.load_event("power_on")

        directive = event["directive"]
        directive["header"]["namespace"] = "Alexa.StepSpeaker"
        directive["header"]["name"] = "AdjustVolume"
        directive["payload"] = {
            "volumeSteps": delta
        }

        return event

    def test_discover_step_speaker(self):
        result = self.invoke("discover")

        capabilities = result["event"]["payload"][
            "endpoints"
        ][0]["capabilities"]

        interfaces = [
            item["interface"] for item in capabilities
        ]

        self.assertIn("Alexa.StepSpeaker", interfaces)

    def test_volume_up(self):
        event = self.make_volume_event(5)
        result = module.lambda_handler(event, None)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )

        self.gateway.assert_called_once_with(
            "volume_up", steps=5
        )

    def test_volume_down(self):
        event = self.make_volume_event(-3)
        result = module.lambda_handler(event, None)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )

        self.gateway.assert_called_once_with(
            "volume_down", steps=3
        )

    def test_volume_zero(self):
        event = self.make_volume_event(0)
        result = module.lambda_handler(event, None)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )

        self.gateway.assert_not_called()

    def test_invalid_volume_steps(self):
        for delta in (21, -21, 1.5, True, "5", None):
            with self.subTest(delta=delta):
                event = self.make_volume_event(delta)
                result = module.lambda_handler(event, None)

                self.assert_error(result, "INVALID_VALUE")
                self.gateway.assert_not_called()

    def test_volume_gateway_failure(self):
        self.gateway.return_value = False

        event = self.make_volume_event(5)
        result = module.lambda_handler(event, None)

        self.assert_error(result, "ENDPOINT_UNREACHABLE")

        self.gateway.assert_called_once_with(
            "volume_up", steps=5
        )

    def test_volume_invalid_endpoint(self):
        event = self.make_volume_event(5)

        event["directive"]["endpoint"]["endpointId"] = (
            "invalid-endpoint"
        )

        result = module.lambda_handler(event, None)

        self.assert_error(result, "NO_SUCH_ENDPOINT")
        self.gateway.assert_not_called()

    def test_default_volume_up(self):
        event = self.make_volume_event(10)
        result = module.lambda_handler(event, None)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )

        self.gateway.assert_called_once_with(
            "volume_up", steps=2
        )

    def test_default_volume_down(self):
        event = self.make_volume_event(-10)
        result = module.lambda_handler(event, None)

        self.assertEqual(
            result["event"]["header"]["name"],
            "Response",
        )

        self.gateway.assert_called_once_with(
            "volume_down", steps=2
        )

    def make_subtitle_event(self, name):
        event = self.load_event("power_on")
        directive = event["directive"]
        directive["header"].update(
            namespace="Alexa.ToggleController",
            name=name,
            instance="REGZA.Subtitle",
        )
        directive["payload"] = {}
        return event

    def test_discover_subtitle(self):
        result = self.invoke("discover")
        capabilities = result["event"]["payload"]["endpoints"][0]["capabilities"]
        cap = next(c for c in capabilities if c["interface"] == "Alexa.ToggleController")
        self.assertEqual(cap["instance"], "REGZA.Subtitle")
        self.assertFalse(cap["properties"]["retrievable"])
        self.assertFalse(cap["properties"]["proactivelyReported"])
        self.assertEqual(
            cap["capabilityResources"]["friendlyNames"],
            [
                {"@type": "text", "value": {"text": name, "locale": "ja-JP"}}
                for name in ("文字表示", "字幕切り替え", "字幕")
            ],
        )
        self.gateway.assert_not_called()

    def check_subtitle(self, name):
        event = self.make_subtitle_event(name)
        result = module.lambda_handler(event, None)
        self.assertEqual(result["event"]["header"]["name"], "Response")
        self.assertEqual(result["event"]["header"]["correlationToken"], event["directive"]["header"]["correlationToken"])
        self.assertEqual(result["event"]["endpoint"]["endpointId"], module.ENDPOINT_ID)
        self.assertEqual(result["context"]["properties"], [])
        self.gateway.assert_called_once_with("subtitle")

    def test_subtitle_on(self):
        self.check_subtitle("TurnOn")

    def test_subtitle_off(self):
        self.check_subtitle("TurnOff")

    def test_subtitle_repeated(self):
        event = self.make_subtitle_event("TurnOn")
        for _ in range(2):
            result = module.lambda_handler(event, None)
            self.assertEqual(result["event"]["header"]["name"], "Response")
        self.assertEqual(self.gateway.call_count, 2)

    def test_subtitle_invalid_instance(self):
        event = self.make_subtitle_event("TurnOn")
        event["directive"]["header"]["instance"] = "unknown"
        self.assert_error(module.lambda_handler(event, None), "INVALID_DIRECTIVE")
        self.gateway.assert_not_called()

    def test_subtitle_invalid_endpoint(self):
        event = self.make_subtitle_event("TurnOff")
        event["directive"]["endpoint"]["endpointId"] = "unknown"
        self.assert_error(module.lambda_handler(event, None), "NO_SUCH_ENDPOINT")
        self.gateway.assert_not_called()

    def test_subtitle_gateway_failure(self):
        self.gateway.return_value = False
        self.assert_error(module.lambda_handler(self.make_subtitle_event("TurnOn"), None), "ENDPOINT_UNREACHABLE")
        self.gateway.assert_called_once_with("subtitle")

    def test_subtitle_gateway_exception(self):
        self.gateway.side_effect = URLError("Connection failed")
        self.assert_error(module.lambda_handler(self.make_subtitle_event("TurnOff"), None), "ENDPOINT_UNREACHABLE")
        self.gateway.assert_called_once_with("subtitle")

    def test_subtitle_unauthorized(self):
        self.auth.return_value = "unauthorized-user"
        self.assert_error(module.lambda_handler(self.make_subtitle_event("TurnOn"), None), "INSUFFICIENT_PERMISSIONS")
        self.gateway.assert_not_called()


    def make_channel_event(self, name, payload):
        event = self.load_event("power_on")
        directive = event["directive"]
        directive["header"].update(namespace="Alexa.ChannelController", name=name)
        directive["payload"] = payload
        return event

    def test_discover_channel_controller(self):
        caps = self.invoke("discover")["event"]["payload"]["endpoints"][0]["capabilities"]
        cap = next(c for c in caps if c["interface"] == "Alexa.ChannelController")
        self.assertEqual(cap["version"], "3")
        self.assertEqual(cap["properties"], {
            "supported": [{"name": "channel"}],
            "proactivelyReported": False, "retrievable": False,
        })
        self.gateway.assert_not_called()

    def check_channel(self, name, payload, action):
        self.gateway.reset_mock()
        event = self.make_channel_event(name, payload)
        result = module.lambda_handler(event, None)
        self.assertEqual(result["event"]["header"]["name"], "Response")
        self.assertEqual(result["event"]["header"]["correlationToken"], event["directive"]["header"]["correlationToken"])
        self.assertEqual(result["event"]["endpoint"]["endpointId"], module.ENDPOINT_ID)
        self.assertEqual(result["context"]["properties"], [])
        self.gateway.assert_called_once_with(action)

    def test_channel_numbers(self):
        for i in range(1, 13):
            with self.subTest(number=i):
                self.check_channel("ChangeChannel", {"channel": {"number": str(i)}}, f"channel_{i}")

    def test_channel_up(self):
        self.check_channel("SkipChannels", {"channelCount": 1}, "channel_up")

    def test_channel_down(self):
        self.check_channel("SkipChannels", {"channelCount": -1}, "channel_down")

    def test_channel_invalid_number(self):
        for number in (None, "0", "13", "101", "04", 4, True, [], {}):
            with self.subTest(number=number):
                event = self.make_channel_event("ChangeChannel", {"channel": {"number": number}})
                self.assert_error(module.lambda_handler(event, None), "INVALID_VALUE")
                self.gateway.assert_not_called()

    def test_channel_name_only(self):
        event = self.make_channel_event("ChangeChannel", {"channelMetadata": {"name": "NHK"}})
        self.assert_error(module.lambda_handler(event, None), "INVALID_VALUE")
        self.gateway.assert_not_called()

    def test_channel_invalid_payload(self):
        for payload in (None, [], {}, {"channel": []}):
            with self.subTest(payload=payload):
                event = self.make_channel_event("ChangeChannel", payload)
                self.assert_error(module.lambda_handler(event, None), "INVALID_VALUE")
                self.gateway.assert_not_called()

    def test_channel_invalid_count(self):
        for count in (None, 0, 2, -2, True, "1", 1.0):
            with self.subTest(count=count):
                event = self.make_channel_event("SkipChannels", {"channelCount": count})
                self.assert_error(module.lambda_handler(event, None), "INVALID_VALUE")
                self.gateway.assert_not_called()

    def test_channel_invalid_endpoint(self):
        event = self.make_channel_event("SkipChannels", {"channelCount": 1})
        event["directive"]["endpoint"]["endpointId"] = "unknown"
        self.assert_error(module.lambda_handler(event, None), "NO_SUCH_ENDPOINT")
        self.gateway.assert_not_called()

    def test_channel_gateway_failure(self):
        self.gateway.return_value = False
        event = self.make_channel_event("ChangeChannel", {"channel": {"number": "4"}})
        self.assert_error(module.lambda_handler(event, None), "ENDPOINT_UNREACHABLE")
        self.gateway.assert_called_once_with("channel_4")

    def test_channel_gateway_exception(self):
        self.gateway.side_effect = URLError("Connection failed")
        event = self.make_channel_event("SkipChannels", {"channelCount": -1})
        self.assert_error(module.lambda_handler(event, None), "ENDPOINT_UNREACHABLE")
        self.gateway.assert_called_once_with("channel_down")

    def test_channel_unauthorized(self):
        self.auth.return_value = "unauthorized-user"
        event = self.make_channel_event("SkipChannels", {"channelCount": 1})
        self.assert_error(module.lambda_handler(event, None), "INSUFFICIENT_PERMISSIONS")
        self.gateway.assert_not_called()


class TestNoRedirect(unittest.TestCase):

    def test_redirect_blocked(self):
        handler = module.NoRedirectHandler()

        for code in (301, 302, 303, 307, 308):
            with self.subTest(code=code):
                result = handler.redirect_request(
                    None,
                    None,
                    code,
                    "Redirect",
                    {},
                    "https://example.invalid/",
                )

                self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
