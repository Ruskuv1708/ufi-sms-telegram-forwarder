"""Check the modem-side Java protocol code against the Python client."""

from __future__ import annotations

import hashlib
import hmac
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import ufi_voice

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "android-voice-gateway/src/com/ufi/voicegateway"


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "JDK is not installed")
class GatewayProtocolJavaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        subprocess.run(
            [
                "javac", "-encoding", "UTF-8", "-d", cls.directory.name,
                str(SOURCES / "GatewayProtocol.java"),
                str(ROOT / "tests/java/GatewayProtocolProbe.java"),
            ],
            check=True, capture_output=True, timeout=120,
        )

    def probe(self, *arguments: str) -> list[str]:
        result = subprocess.run(
            ["java", "-cp", self.directory.name,
             "com.ufi.voicegateway.GatewayProtocolProbe", *arguments],
            check=True, capture_output=True, text=True, timeout=60,
        )
        return result.stdout.splitlines()

    def test_proof_matches_python_client(self) -> None:
        token, nonce = "0f" * 32, "a1" * 32
        material = f"{ufi_voice.AUTH_DOMAIN}\n8765\n{nonce}\nDIAL +998901234567"
        expected = hmac.new(token.encode(), material.encode(), hashlib.sha256).hexdigest()
        self.assertEqual(
            self.probe("proof", token, "8765", nonce, "DIAL +998901234567"), [expected]
        )

    def test_dial_numbers(self) -> None:
        self.assertEqual(
            self.probe("dial", "+998 (90) 123-45-67", "12345", "*100#", "90+1234567", "1" * 21),
            ["[+998901234567]", "[]", "[]", "[]", "[]"],
        )

    def test_line_reader_limits(self) -> None:
        self.assertEqual(self.probe("lines"), ["one", "two", "last", "line too long"])

    def test_line_reader_stops_trickling_client(self) -> None:
        self.assertEqual(self.probe("slow"), ["line took too long"])


class AudioSlotOrderTests(unittest.TestCase):
    def test_audio_slot_is_taken_only_after_authentication(self) -> None:
        source = (SOURCES / "VoiceGatewayService.java").read_text(encoding="utf-8")
        for name, flag in (("handleDownlink", "downlinkBusy"), ("handleUplink", "uplinkBusy")):
            body = source.split(f"private void {name}(", 1)[1]
            self.assertLess(
                body.index("authenticateStream("), body.index(f"{flag}.compareAndSet(false, true)")
            )


if __name__ == "__main__":
    unittest.main()
