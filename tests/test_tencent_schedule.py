import asyncio
import unittest
from datetime import datetime
from unittest.mock import AsyncMock, Mock

from uploader.tencent_uploader.main import TencentBaseUploader


class TencentScheduleTests(unittest.TestCase):
    def test_selects_minutes_and_rejects_picker_mismatch(self):
        async def scenario(actual):
            page = Mock(click=AsyncMock(), inner_text=AsyncMock(return_value="12月"),
                        query_selector_all=AsyncMock(return_value=[]), wait_for_timeout=AsyncMock())
            label = Mock(click=AsyncMock())
            time_input = Mock(click=AsyncMock(), input_value=AsyncMock(return_value=actual))
            hour = Mock(get_by_text=Mock(return_value=Mock(click=AsyncMock())))
            minute = Mock(get_by_text=Mock(return_value=Mock(click=AsyncMock())))
            nodes = {
                'input[placeholder="请选择时间"]': Mock(first=time_input),
                'ol.weui-desktop-picker__time__hour': Mock(first=hour),
                'ol.weui-desktop-picker__time__minute': Mock(first=minute),
                'div.input-editor': Mock(click=AsyncMock()),
                'label': Mock(filter=Mock(return_value=Mock(nth=Mock(return_value=label)))),
            }
            page.locator.side_effect = nodes.__getitem__
            uploader = TencentBaseUploader(0, "unused")
            if actual == "13:30":
                await uploader.set_schedule_time_tencent(page, datetime(2026, 12, 10, 13, 30))
            else:
                with self.assertRaisesRegex(RuntimeError, "期望 13:30，实际 13:00"):
                    await uploader.set_schedule_time_tencent(page, datetime(2026, 12, 10, 13, 30))
            hour.get_by_text.assert_called_once_with("13", exact=True)
            minute.get_by_text.assert_called_once_with("30", exact=True)
            minute.get_by_text.return_value.click.assert_awaited_once()

        for actual in ("13:30", "13:00"):
            with self.subTest(actual=actual):
                asyncio.run(scenario(actual))
