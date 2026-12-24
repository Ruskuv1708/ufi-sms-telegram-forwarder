from pathlib import Path
import contextlib
import io
import tempfile
import unittest
from unittest import mock

import ufi_sms


class SmsDurabilityTests(unittest.TestCase):
    def message(self, index: int) -> ufi_sms.SmsMessage:
        return ufi_sms.SmsMessage(
            storage="ME",
            index=index,
            status="REC READ",
            sender="+998900000000",
            timestamp=f"2026-09-25 12:00:{index:02d}",
            body="message-" + str(index) + "-" + "x" * 80,
            raw_pdu=f"AA{index:02x}",
        )

    def test_private_archive_rotates_and_remains_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inbox.jsonl"
            for index in range(6):
                ufi_sms.append_archive(path, self.message(index), maximum_bytes=350, backups=2)
            messages, keys = ufi_sms.load_archive(path, backups=2)
            self.assertTrue(path.exists())
            self.assertTrue(path.with_name("inbox.jsonl.1").exists())
            self.assertLessEqual(len(messages), 6)
            self.assertEqual(messages[-1].index, 5)
            self.assertIn(ufi_sms.message_key(self.message(5)), keys)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_polling_intervals_are_bounded(self) -> None:
        parser = ufi_sms.build_parser()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args(["watch", "--interval", "0"])
            with self.assertRaises(SystemExit):
                parser.parse_args(["watch", "--telegram-retry", "0"])

    def test_pending_state_is_bounded_with_matching_keys(self) -> None:
        messages = [self.message(index) for index in range(5)]
        archived = {ufi_sms.message_key(message) for message in messages}
        with mock.patch.object(ufi_sms, "MAX_PENDING_MESSAGES", 3):
            ufi_sms.trim_pending_state(messages, archived)
        self.assertEqual([message.index for message in messages], [2, 3, 4])
        self.assertEqual(archived, {ufi_sms.message_key(message) for message in messages})



def pack_septets(text: str) -> bytes:
    bits = 0
    for position, character in enumerate(text):
        bits |= ufi_sms.GSM7_DEFAULT.index(character) << (7 * position)
    return bits.to_bytes((len(text) * 7 + 7) // 8, "little")


def deliver_pdu(sender: str, body: str) -> str:
    """Build an SMS-DELIVER PDU with an alphanumeric sender (3GPP TS 23.040)."""
    # Address-Length counts useful semi-octets, not characters (9.1.2.5).
    semi_octets = (len(sender) * 7 + 3) // 4
    payload = body.encode("utf-16-be")
    return (
        bytes([0x00, 0x04, semi_octets, 0xD0])
        + pack_septets(sender)
        + bytes([0x00, 0x08])
        + bytes.fromhex("62218011220002")
        + bytes([len(payload)])
        + payload
    ).hex()


class PduDecodingTests(unittest.TestCase):
    def test_alphanumeric_sender_of_every_length(self) -> None:
        for length in range(1, 12):
            sender = "KAPITALBANK"[:length]
            with self.subTest(sender=sender):
                decoded = ufi_sms.decode_pdu(deliver_pdu(sender, "Код 1234"))
                self.assertEqual(decoded["sender"], sender)
                self.assertEqual(decoded["body"], "Код 1234")
                self.assertEqual(decoded["timestamp"], "2026-12-08 11:22:00")

    def test_published_numeric_sender_example(self) -> None:
        decoded = ufi_sms.decode_pdu(
            "07917283010010F5040BC87238880900F10000993092516195800AE8329BFD4697D9EC37"
        )
        self.assertEqual(decoded["sender"], "27838890001")
        self.assertEqual(decoded["body"], "hellohello")

    def test_every_truncation_is_a_modem_error_or_decodes(self) -> None:
        pdu = deliver_pdu("Ucell", "ok")
        for size in range(0, len(pdu), 2):
            with self.subTest(octets=size // 2):
                with contextlib.suppress(ufi_sms.ModemError):
                    ufi_sms.decode_pdu(pdu[:size])

    def test_corrupt_message_does_not_hide_the_others(self) -> None:
        good = deliver_pdu("Ucell", "ok")
        response = f"+CMGL: 1,1,,2\n{good[:4]}\n+CMGL: 2,1,,20\n{good}\n"
        messages = ufi_sms.parse_message_list(response, "ME")
        self.assertEqual([item.index for item in messages], [1, 2])
        self.assertIn("Could not decode", messages[0].body)
        self.assertEqual((messages[1].sender, messages[1].body), ("Ucell", "ok"))


class DeleteCommandTests(unittest.TestCase):
    def test_delete_keeps_the_receive_storage(self) -> None:
        modem = mock.MagicMock(spec=ufi_sms.UfiModem)
        modem.__enter__.return_value = modem
        args = ufi_sms.build_parser().parse_args(["delete", "3", "--storage", "SM", "--yes"])
        with (
            mock.patch.object(ufi_sms, "UfiModem", return_value=modem),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(args.handler(args), 0)
        modem.configure_sms.assert_not_called()
        modem.select_sms_storage.assert_called_once_with("SM")
        modem.command.assert_called_once_with("AT+CMGD=3")


if __name__ == "__main__":
    unittest.main()
