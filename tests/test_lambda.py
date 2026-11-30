import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('regza_lambda', ROOT / 'lambda' / 'lambda_function.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class TestLambda(unittest.TestCase):
    def invoke(self, name):
        event = json.loads((ROOT / 'tests' / (name + '.json')).read_text())
        return module.lambda_handler(event, None)

    def test_discover(self):
        result = self.invoke('discover')['event']
        self.assertEqual(result['header']['name'], 'Discover.Response')
        self.assertEqual(result['payload']['endpoints'][0]['endpointId'], 'regza-55z700x')

    def check_power(self, name, state, token):
        result = self.invoke(name)
        self.assertEqual(result['event']['header']['name'], 'Response')
        self.assertEqual(result['event']['header']['correlationToken'], token)
        self.assertEqual(result['event']['endpoint']['endpointId'], 'regza-55z700x')
        self.assertEqual(result['context']['properties'][0]['value'], state)

    def test_power_on(self):
        self.check_power('power_on', 'ON', 'test-correlation-002')

    def test_power_off(self):
        self.check_power('power_off', 'OFF', 'test-correlation-003')
