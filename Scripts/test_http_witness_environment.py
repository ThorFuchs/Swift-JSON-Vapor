#!/usr/bin/env python3
"""Verify the TCP witness cannot inherit a container's bind address."""
import unittest

from http_witness import demo_environment


class DemoEnvironmentTests(unittest.TestCase):
    def test_container_address_overrides_do_not_escape_loopback(self):
        inherited = {'HOSTNAME': 'container-id', 'PORT': '12', 'BIND': '0.0.0.0:80',
                     'UNIX_SOCKET': '/tmp/test.sock', 'OTHER': 'preserved'}
        result = demo_environment(inherited, 43210)
        self.assertEqual(result['HOSTNAME'], '127.0.0.1')
        self.assertEqual(result['JSONVAPOR_PORT'], '43210')
        self.assertEqual(result['OTHER'], 'preserved')
        for key in ('PORT', 'BIND', 'UNIX_SOCKET'):
            self.assertNotIn(key, result)
        self.assertEqual(inherited['HOSTNAME'], 'container-id')


if __name__ == '__main__':
    unittest.main()
