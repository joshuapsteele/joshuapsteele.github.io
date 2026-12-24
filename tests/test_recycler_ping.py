import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch, MagicMock

BASE = Path(__file__).resolve().parents[1] / 'tools/evergreen-recycler'


def load(name):
    spec = importlib.util.spec_from_file_location(name, BASE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with patch.dict(sys.modules, {'app': load('app')}):
    client = load('healthchecks_ping')
    monitor = load('healthcheck')


class PingTests(unittest.TestCase):
    def test_signals_only(self):
        url = 'https://hc-ping.com/' + '-'.join('0' * n for n in (8, 4, 4, 4, 12))
        with patch.object(client, 'cipher') as box, patch.object(client, 'SEALED'), patch.object(client, 'build_opener') as build:
            box.return_value.decrypt.return_value = url.encode()
            send = build.return_value.open
            reply = send.return_value.__enter__.return_value
            reply.status = 200
            reply.read.return_value = b'OK'
            for healthy, suffix in [(True, ''), (False, '/fail')]:
                self.assertTrue(client.deliver(healthy))
                request = send.call_args.args[0]
                self.assertEqual(request.full_url, url + suffix)
                self.assertEqual(request.data, b'')
            send.side_effect = TimeoutError()
            send.reset_mock()
            with patch.object(client.time, 'sleep'):
                self.assertFalse(client.deliver(True))
                self.assertEqual(send.call_count, 3)
            box.return_value.decrypt.return_value = b'https://example.org/'
            self.assertFalse(client.deliver(True))
            self.assertEqual(send.call_count, 3)

    def test_only_recorded_checks_signal_and_exceptions_fail_closed(self):
        with patch.dict(sys.modules, {'healthchecks_ping': client}), patch.object(client, 'deliver', return_value=True) as send, \
                patch.object(monitor, 'ROOT', MagicMock()), patch.object(monitor, 'check') as check, patch('builtins.print'):
            check.return_value = {'healthy': True}
            with patch.object(sys, 'argv', ['healthcheck.py']):
                self.assertEqual(monitor.main(), 0)
                send.assert_not_called()
            with patch.object(sys, 'argv', ['healthcheck.py', '--record']):
                self.assertEqual(monitor.main(), 0)
                send.assert_called_once_with(True)
                check.side_effect = RuntimeError()
                self.assertEqual(monitor.main(), 1)
                send.assert_called_with(False)
