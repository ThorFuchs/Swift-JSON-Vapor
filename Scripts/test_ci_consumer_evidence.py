#!/usr/bin/env python3
"""Check failure-path preservation of real independent consumer inputs."""
from pathlib import Path
import tempfile
import unittest
from ci_qualify import preserve_consumer

class ConsumerEvidenceTests(unittest.TestCase):
    def test_failed_lane_preserves_actual_lock_without_build_outputs(self):
        with tempfile.TemporaryDirectory(prefix='jsonvapor-consumer-evidence-') as tmp:
            root=Path(tmp);consumer=root/'consumer';consumer.mkdir();out=root/'out';out.mkdir()
            (consumer/'Package.swift').write_text('// fixture')
            (consumer/'Package.resolved').write_text('fixture-lock')
            (consumer/'.build').mkdir();(consumer/'.build/artifact').write_text('artifact')
            try:
                try:raise RuntimeError('simulated failed lane')
                finally:preserve_consumer(consumer,out)
            except RuntimeError:pass
            saved=out/'NativePublicConsumer'
            self.assertEqual((saved/'Package.resolved').read_text(),'fixture-lock')
            self.assertEqual((saved/'Package.swift').read_text(),'// fixture')
            self.assertFalse((saved/'.build').exists())

if __name__=='__main__':unittest.main()
