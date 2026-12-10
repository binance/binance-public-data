import contextlib
import io
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from utility import download_file


class Response(io.BytesIO):
    def __init__(self, body, length):
        super().__init__(body)
        self.length = length

    def getheader(self, name):
        return self.length


class DownloadFileTests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        tmp = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ, STORE_DIRECTORY=tmp))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.urlopen = stack.enter_context(patch('utility.urllib.request.urlopen'))
        self.dest = Path(tmp, 'data', 'fixture.zip')

    def download(self):
        download_file('data/', 'fixture.zip')

    def test_short_transfer_is_not_cached_and_next_run_can_retry(self):
        self.urlopen.side_effect = [Response(b'123', '10'), Response(b'1234567890', '10')]
        with self.assertRaisesRegex(OSError, 'expected 10 bytes, received 3'):
            self.download()
        self.assertFalse(self.dest.exists())
        self.assertEqual(list(self.dest.parent.iterdir()), [])
        self.download()
        self.assertEqual(self.dest.read_bytes(), b'1234567890')
        self.assertEqual(self.urlopen.call_count, 2)

    def test_read_error_does_not_leave_a_final_file(self):
        class Interrupted(Response):
            def read(self, size):
                if self.tell():
                    raise ConnectionResetError('connection interrupted')
                return super().read(size)

        self.urlopen.return_value = Interrupted(b'123', '10')
        with self.assertRaises(ConnectionResetError):
            self.download()
        self.assertFalse(self.dest.exists())
        self.assertEqual(list(self.dest.parent.iterdir()), [])

    def test_response_without_content_length(self):
        self.urlopen.return_value = Response(b'unknown size', None)
        self.download()
        self.assertEqual(self.dest.read_bytes(), b'unknown size')

    def test_existing_file_is_not_redownloaded(self):
        self.dest.parent.mkdir()
        self.dest.write_bytes(b'cached')
        self.download()
        self.urlopen.assert_not_called()
        self.assertEqual(self.dest.read_bytes(), b'cached')

    def test_missing_archive_is_not_written(self):
        self.urlopen.side_effect = urllib.error.HTTPError(
            'https://example.invalid/fixture.zip', 404, 'Not found', {}, io.BytesIO()
        )
        self.download()
        self.assertFalse(self.dest.exists())
