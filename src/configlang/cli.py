"""Параметры командной строки и работа с файлами UTF-8."""

import argparse
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from .language import ConfigurationError, translate


EXIT_IO_ERROR = 1
EXIT_INVALID_CONFIG = 2


def make_parser():
    """Задать обязательные пути для чтения и записи."""
    parser = argparse.ArgumentParser(
        description="Преобразовать учебную конфигурацию варианта 20 в JSON"
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path,
        metavar="FILE", help="входной файл конфигурации (UTF-8)",
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path,
        metavar="FILE", help="выходной JSON-файл (UTF-8)",
    )
    return parser


def write_json(path, data):
    """Заменить выходной файл только после полной записи JSON."""
    encoded = json.dumps(data, ensure_ascii=False, indent=2)
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", delete=False,
            dir=path.parent, prefix=".config-", suffix=".tmp",
        ) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(encoded + "\n")
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main(argv=None):
    """Преобразовать один файл и вернуть код завершения."""
    options = make_parser().parse_args(argv)

    try:
        source = options.input.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        print(f"{options.input}: ошибка чтения: {error}", file=sys.stderr)
        return EXIT_IO_ERROR

    try:
        write_json(options.output, translate(source))
    except ConfigurationError as error:
        location = f"{options.input}:{error.line}:{error.column}"
        print(f"{location}: {error}", file=sys.stderr)
        return EXIT_INVALID_CONFIG
    except RecursionError:
        print(f"{options.input}: слишком глубокая вложенность",
              file=sys.stderr)
        return EXIT_INVALID_CONFIG
    except OSError as error:
        print(f"{options.output}: ошибка записи: {error}", file=sys.stderr)
        return EXIT_IO_ERROR

    return 0
