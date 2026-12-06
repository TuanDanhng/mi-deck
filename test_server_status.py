import json
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import server_status as app


class DeckTest(unittest.TestCase):
    def test_private_dashboard(self):
        with patch.object(app.subprocess, 'check_output', return_value=b'{"percentage":61}'), \
                patch.object(app, 'up', return_value=True), \
                app.HTTPServer(('127.0.0.1', 0), app.Handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f'http://127.0.0.1:{server.server_port}'
                with urlopen(base, timeout=3) as response:
                    self.assertIn(b'Mi 9T Deck', response.read())
                with urlopen(base + '/status', timeout=3) as response:
                    data = json.load(response)
                    self.assertEqual(data['percentage'], 61)
                    self.assertGreater(data['total_gib'], 0)
                    self.assertEqual(len(data['services']), len(app.SERVICES))
                    self.assertEqual(data['shortcuts'], app.SHORTCUTS)
                with self.assertRaises(HTTPError) as err:
                    urlopen(Request(base + '/status', headers={'Host': 'invalid.example'}), timeout=3)
                self.assertEqual(err.exception.code, 403)
            finally:
                server.shutdown()
                thread.join()
