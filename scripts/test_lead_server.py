import http.client
import json
import threading
import unittest

import lead_server


class InvalidLocationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post_loc(self, loc):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        try:
            connection.request(
                "POST",
                "/api/tax",
                body=json.dumps({"loc": loc}),
                headers={"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_non_numeric_and_fractional_locs_return_json_400(self):
        for loc in ("abc", "430300000.5"):
            with self.subTest(loc=loc):
                status, payload = self.post_loc(loc)
                self.assertEqual(status, 400)
                self.assertEqual(payload, {"error": "unknown location"})


if __name__ == "__main__":
    unittest.main()
