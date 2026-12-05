import asyncio
import unittest
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

from uploader.douyin_uploader.main import DouYinBaseUploader


class DouyinScheduleTests(unittest.TestCase):
    def test_native_adapter_helper_verifies_exact_schedule(self):
        async def scenario(actual):
            schedule = Mock(click=AsyncMock(), input_value=AsyncMock(return_value=actual))
            page = Mock(
                locator=Mock(return_value=Mock(first=schedule, click=AsyncMock())),
                keyboard=AsyncMock(),
            )
            with patch('uploader.douyin_uploader.main.asyncio.sleep', AsyncMock()):
                if actual == '2026-12-10 13:30':
                    await DouYinBaseUploader.set_schedule_time_douyin(object(), page, datetime(2026, 12, 10, 13, 30))
                    self.assertEqual(schedule.input_value.await_count, 1)
                else:
                    with self.assertRaisesRegex(RuntimeError, '定时时间未正确写入'):
                        await DouYinBaseUploader.set_schedule_time_douyin(object(), page, datetime(2026, 12, 10, 13, 30))
                    self.assertEqual(schedule.input_value.await_count, 3)
            page.keyboard.type.assert_awaited_with('2026-12-10 13:30')

        for actual in ('2026-12-10 13:30', '2026-12-10 13:00'):
            with self.subTest(actual=actual):
                asyncio.run(scenario(actual))
