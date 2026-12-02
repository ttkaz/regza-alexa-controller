
import hmac

from flask import Blueprint, request, jsonify
import requests

from regza_control import RegzaController


CHANNEL_KEYS = {f"channel_{i}": str(i) for i in range(1, 13)}
SINGLE_KEYS = {
    "power_on": "power_on",
    "power_off": "power_off",
    "subtitle": "subtitle",
    "channel_up": "channel_up",
    "channel_down": "channel_down",
    **CHANNEL_KEYS,
}
VOLUME_ACTIONS = ("volume_up", "volume_down")


def create_regza_gateway(config, token):

    if not isinstance(token, str) or not token:
        raise ValueError("Gateway token is required")

    bp = Blueprint("regza_gateway", __name__)

    @bp.post("/regza/control")
    def control():

        # Gateway authentication
        authorization = request.headers.get(
            "Authorization", ""
        )

        if not hmac.compare_digest(
            authorization.encode("utf-8"),
            f"Bearer {token}".encode("utf-8"),
        ):
            return jsonify(status="unauthorized"), 401

        # Request validation
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(status="invalid_request"), 400

        action = data.get("action")
        steps = data.get("steps", 1)

        if not isinstance(action, str) or (
            action not in SINGLE_KEYS and action not in VOLUME_ACTIONS
        ):
            return jsonify(
                status="unsupported_action"
            ), 400

        if type(steps) is not int or not 1 <= steps <= 20:
            return jsonify(status="invalid_steps"), 400

        if action in SINGLE_KEYS and steps != 1:
            return jsonify(status="invalid_steps"), 400

        # REGZA control
        controller = RegzaController(
            regza_ip=config["ip"],
            user_id=config["user_id"],
            user_pw=config["user_pw"],
        )

        try:
            # Single key control (power / subtitle / channel)
            if action in SINGLE_KEYS:

                if not controller.send_key(SINGLE_KEYS[action]):
                    return jsonify(status="regza_error"), 502

                return jsonify(
                    status="ok",
                    action=action,
                ), 200

            # Relative volume control
            delta = (
                steps if action == "volume_up"
                else -steps
            )

            completed = controller.adjust_volume(delta)

            if completed != steps:
                return jsonify(
                    status="regza_error",
                    action=action,
                    steps=steps,
                    completed=completed,
                ), 502

            return jsonify(
                status="ok",
                action=action,
                steps=steps,
                completed=completed,
            ), 200

        except requests.exceptions.Timeout:
            return jsonify(status="timeout"), 504

        except requests.exceptions.RequestException:
            return jsonify(status="connection_error"), 502

    return bp
