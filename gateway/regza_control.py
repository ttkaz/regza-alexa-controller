
"""REGZA HTTP remote control module."""
import time
import requests
from requests.auth import HTTPDigestAuth

from regza_remote_keys import REMOTE_KEYS_CONFIRMED


class RegzaController:

    def __init__(
        self,
        regza_ip: str,
        user_id: str,
        user_pw: str,
        timeout: float = 3.0,
    ):
        self.url = f"http://{regza_ip}/remote/remote.htm"
        self.auth = HTTPDigestAuth(user_id, user_pw)
        self.timeout = timeout

    def send_key(self, key_name: str) -> bool:
        if key_name not in REMOTE_KEYS_CONFIRMED:
            raise ValueError(f"Unsupported key: {key_name}")

        response = requests.get(
            self.url,
            params={
                "key": REMOTE_KEYS_CONFIRMED[key_name],
            },
            auth=self.auth,
            timeout=self.timeout,
            allow_redirects=False,
        )

        return (
            response.status_code == 200
            and response.text.strip() == "0"
        )

    def power_on(self) -> bool:
        return self.send_key("power_on")

    def power_off(self) -> bool:
        return self.send_key("power_off")

    def adjust_volume(self, steps: int) -> int:
        if type(steps) is not int or not 1 <= abs(steps) <= 20:
            raise ValueError("Invalid volume steps")

        action = (
            "volume_up" if steps > 0
            else "volume_down"
        )

        completed = 0

        for i in range(abs(steps)):
            if i > 0:
                time.sleep(0.1)

            if not self.send_key(action):
                break

            completed += 1

        return completed
    