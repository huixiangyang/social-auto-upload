import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, patch

from patchright.async_api import async_playwright

from uploader.tencent_uploader.main import TencentVideo


class DeliverySafetyTests(unittest.TestCase):
    def test_single_submit_requires_own_success_receipt(self):
        async def scenario(mode):
            clock = [0.0]
            callbacks = {}
            button = Mock(wait_for=AsyncMock(), get_attribute=AsyncMock(return_value=''),
                          is_disabled=AsyncMock(return_value=False))
            missing = Mock(count=AsyncMock(return_value=0))
            page = Mock(url='https://channels.weixin.qq.com/login.html',
                        get_by_role=Mock(return_value=Mock(first=button)))
            page.locator.return_value.filter.return_value.first = missing
            page.on.side_effect = lambda name, callback: callbacks.update({name: callback})

            async def wait(milliseconds):
                clock[0] += milliseconds / 1000
                await asyncio.sleep(0)

            async def click(**options):
                if options.get('trial'):
                    return
                if mode == 'disconnect':
                    raise RuntimeError('连接中断')
                if mode == 'no_receipt':
                    return
                url = ('https://example.invalid' if mode == 'wrong_host' else
                       'https://channels.weixin.qq.com') + '/cgi-bin/post/post_create'
                response = Mock(url=url, request=Mock(method='POST'),
                                json=AsyncMock(return_value={'errCode': 0 if mode != 'rejected' else 1}))
                callbacks['response'](response)

            page.wait_for_timeout = wait
            button.click = AsyncMock(side_effect=click)
            video = TencentVideo('测试', 'unused.mp4', [], 0, 'unused.json')
            video._dismiss_switch_account_dialog = AsyncMock()
            video.save_upload_diagnostic = AsyncMock()
            with patch('uploader.tencent_uploader.main.time.monotonic', side_effect=lambda: clock[0]):
                if mode == 'success':
                    await video.submit_publish(page)
                else:
                    with self.assertRaises(RuntimeError):
                        await video.submit_publish(page)
            real_clicks = [call for call in button.click.await_args_list if not call.kwargs.get('trial')]
            self.assertEqual(len(real_clicks), 1)
            page.remove_listener.assert_called_once_with('response', callbacks['response'])

        for mode in ('success', 'no_receipt', 'wrong_host', 'rejected', 'disconnect'):
            with self.subTest(mode=mode):
                asyncio.run(scenario(mode))

    def test_explicit_thumbnail_failure_stops_submission(self):
        async def scenario():
            video = TencentVideo('测试', 'unused.mp4', [], 0, 'unused.json')
            video.open_thumbnail_dialog = AsyncMock(return_value=Mock())
            video.upload_thumbnail_in_dialog = AsyncMock(side_effect=RuntimeError('裁剪失败'))
            with self.assertRaisesRegex(RuntimeError, '裁剪失败'):
                await video.set_single_thumbnail(Mock(), 'cover.png', ['.cover'], ['编辑封面'], '3:4')
        asyncio.run(scenario())

    def test_cover_dialog_uses_its_own_visible_title(self):
        async def scenario():
            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch(headless=True, channel='chrome')
                try:
                    page = await browser.new_page()
                    await page.set_content('''
                        <div class="weui-desktop-dialog__wrp" style="display:none">
                          <div class="weui-desktop-dialog" id="old"><div class="weui-desktop-dialog__hd">
                            <h3 class="weui-desktop-dialog__title">编辑封面</h3></div></div>
                        </div>
                        <div class="weui-desktop-dialog__wrp">
                          <div class="weui-desktop-dialog" id="current"><div class="weui-desktop-dialog__hd">
                            <h3 class="weui-desktop-dialog__title">编辑封面</h3></div>
                            <div style="display:none"><h3>裁剪封面图</h3></div>
                          </div>
                        </div>
                    ''')
                    video = TencentVideo('测试', 'unused.mp4', [], 0, 'unused.json')
                    dialog = await video.find_visible_dialog_by_title(page, '编辑封面')
                    self.assertEqual(await dialog.get_attribute('id'), 'current')
                    self.assertIsNone(await video.find_visible_dialog_by_title(page, '裁剪封面图'))
                finally:
                    await browser.close()
        asyncio.run(scenario())
