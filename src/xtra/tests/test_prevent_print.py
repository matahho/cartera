import pytest
import os
from core.settings.base import BASE_DIR

# Add any file or directory to exclude
EXCLUDE_DIRS = ['migrations', 'venv', '__pycache__']
EXCLUDE_FILES = ['test_prevent_print.py']


@pytest.mark.django_db()
class TestAvoidPrint:
    def _find_print_statements_in_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as file:
            for line_num, line in enumerate(file, start=1):
                if 'print(' in line and 'blueprint(' not in line:
                    return file_path, line_num, line.strip()
        return None

    def test_readAllProjectFiles_assertThereisNoPrintStatementInCodeBase_successful(
        self,
    ):
        violations = []

        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            for file in files:
                if file in EXCLUDE_FILES:
                    continue
                if file.endswith('.py'):
                    result = self._find_print_statements_in_file(
                        os.path.join(root, file)
                    )
                    if result:
                        violations.append(result)

        if violations:
            violations_text = '\n'.join(
                f'{path}:{line_num}: {line}' for path, line_num, line in violations
            )
            pytest.fail(
                f'Found print statements in the following files:\n{violations_text}'
            )
