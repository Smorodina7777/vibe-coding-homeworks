import ast
from pathlib import Path
import unittest


PROJECT_DIR = Path(__file__).resolve().parents[1]


class ProjectStructureTests(unittest.TestCase):
    def test_required_files_exist(self):
        for name in ("vk_bot.py", "vk_token_check.py", "requirements.txt", ".env.example"):
            self.assertTrue((PROJECT_DIR / name).is_file(), name)

    def test_python_files_have_valid_syntax(self):
        for name in ("vk_bot.py", "vk_token_check.py"):
            source = (PROJECT_DIR / name).read_text(encoding="utf-8")
            ast.parse(source, filename=name)

    def test_secrets_are_not_hardcoded(self):
        source = (PROJECT_DIR / "vk_bot.py").read_text(encoding="utf-8")
        self.assertIn('os.getenv(\'VK_TOKEN\')', source)
        self.assertIn('os.getenv(\'PROXYAPI_KEY\')', source)


if __name__ == "__main__":
    unittest.main()
