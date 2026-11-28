import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from dialogues import Dialogues


class DialogueTest(unittest.TestCase):
    def test_persistence_and_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "test.db"
            store = Dialogues(p)
            first = store.new(10, "Деловой")
            second = store.new(10, "Творческий")
            self.assertFalse(store.select(11, first))
            self.assertTrue(store.select(10, first))
            store.append(10, first, "Вопрос", "Ответ")
            store = Dialogues(p)
            self.assertEqual(store.active(10), (first, "Деловой"))
            self.assertEqual(store.list(10), [(second, "Творческий"), (first, "Деловой")])
            self.assertEqual(store.history(10, first)[-1]["content"], "Ответ")
            self.assertEqual(store.history(11, first), [])


class HandlerTest(unittest.IsolatedAsyncioTestCase):
    async def test_menu_modes_and_context(self):
        import bot

        registered = []
        vk = Mock()
        vk.on.message.return_value = lambda handler: registered.append(handler)
        with tempfile.TemporaryDirectory() as folder:
            store = Dialogues(Path(folder) / "test.db")
            with patch.dict("os.environ", {
                "VK_TOKEN": "test-only", "PROXYAPI_KEY": "test-only", "VK_TEST_USERS": "10"
            }), patch.object(bot, "load_dotenv"), patch.object(bot, "Bot", return_value=vk), \
                 patch.object(bot, "Dialogues", return_value=store):
                bot.main()

            async def send(text, user=10):
                answer = AsyncMock()
                await registered[0](SimpleNamespace(text=text, from_id=user, peer_id=user, answer=answer))
                return answer

            self.assertIn("Выбери режим", (await send("/start")).call_args.args[0])
            self.assertIn("Деловой", (await send("Деловой")).call_args.args[0])
            with patch.object(bot, "ask", new_callable=AsyncMock, return_value="План из двух шагов") as ask:
                self.assertEqual((await send("Как подготовить каталог?")).call_args.args[0], "План из двух шагов")
                self.assertEqual(ask.call_args.args[3], "Деловой")
                await send("Какой первый шаг?")
                self.assertEqual(ask.call_args.args[4][0]["content"], "Как подготовить каталог?")
                (await send("Неавторизованный запрос", user=11)).assert_not_called()
                self.assertEqual(ask.await_count, 2)
            await send("Творческий")
            self.assertIn("Диалог 1: Деловой", (await send("Мои диалоги")).call_args.args[0])
            self.assertIn("Диалог 2: Творческий", (await send("Мои диалоги")).call_args.args[0])
            self.assertEqual((await send("Диалог 1")).call_args.args[0], "Диалог открыт.")
            self.assertEqual(store.active(10), (1, "Деловой"))

    async def test_one_time_demo_activation_and_paid_limit(self):
        import bot

        code = 'test-fixture-123456789'
        registered = []
        vk = Mock()
        vk.on.message.return_value = registered.append
        with tempfile.TemporaryDirectory() as folder:
            store = Dialogues(Path(folder) / 'demo.db')
            with patch.dict('os.environ', {'VK_TOKEN': 'test-only', 'PROXYAPI_KEY': 'test-only',
                                          'VK_TEST_USERS': '', 'VK_TEST_CODE': code}), \
                 patch.object(bot, 'load_dotenv'), patch.object(bot, 'Bot', return_value=vk), \
                 patch.object(bot, 'Dialogues', return_value=store):
                bot.main()

            async def send(text, user=10, peer=None):
                answer = AsyncMock()
                await registered[0](SimpleNamespace(text=text, from_id=user,
                                                     peer_id=user if peer is None else peer, answer=answer))
                return answer

            (await send(code, peer=2000000001)).assert_not_called()
            (await send('Обычный')).assert_not_called()
            self.assertIn('Выбери режим', (await send(code)).call_args.args[0])
            (await send(code, user=11)).assert_not_called()
            await send('Обычный')
            with patch.object(bot, 'ask', new_callable=AsyncMock, return_value='Учебный ответ') as ask:
                self.assertEqual((await send('Вопрос 1')).call_args.args[0], 'Учебный ответ')
                self.assertIn('уже выполнен', (await send('Вопрос 2')).call_args.args[0])
                ask.assert_awaited_once()
            self.assertIn('Диалог 1: Обычный', (await send('Мои диалоги')).call_args.args[0])
