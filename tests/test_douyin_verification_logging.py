import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from uploader.douyin_uploader.main import DouYinVideo


class VerificationLoggingTests(unittest.TestCase):
    def test_code_is_filled_and_consumed_but_never_logged(self):
        async def scenario(code_file):
            button = Mock(count=AsyncMock(return_value=1), is_visible=AsyncMock(return_value=True),
                          click=AsyncMock())
            page = Mock(locator=Mock(return_value=Mock(first=button)), wait_for_timeout=AsyncMock())
            sms_input = Mock(click=AsyncMock(), fill=AsyncMock())
            with patch('uploader.douyin_uploader.main.douyin_logger') as logger:
                await DouYinVideo._submit_sms_verify_code(object(), page, sms_input, '824619', str(code_file))
            sms_input.fill.assert_awaited_once_with('824619')
            self.assertFalse(code_file.exists())
            self.assertNotIn('824619', str(logger.mock_calls))

        with tempfile.TemporaryDirectory() as folder:
            code_file = Path(folder) / 'verify_code.txt'
            code_file.write_text('824619')
            asyncio.run(scenario(code_file))
