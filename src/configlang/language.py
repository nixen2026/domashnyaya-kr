"""Разбор и вычисление значений учебного языка."""

from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError


GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark(
    GRAMMAR.read_text(encoding="utf-8"),
    parser="lalr",
    maybe_placeholders=False,
)


class ConfigurationError(ValueError):
    """Ошибка входного текста с координатами."""

    def __init__(self, line, column, message):
        """Сохранить координаты и описание ошибки."""
        self.line = line
        self.column = column
        super().__init__(message)


@v_args(inline=True)
class Evaluator(Transformer):
    """Преобразовать дерево разбора в значения Python."""

    def __init__(self):
        """Создать таблицу констант для одного документа."""
        super().__init__()
        self.constants = {}

    def start(self, *parts):
        """Вернуть корневое значение после объявления констант."""
        return parts[-1]

    def declaration(self, name, value):
        """Добавить вычисленное значение в таблицу констант."""
        if name in self.constants:
            raise ConfigurationError(
                name.line, name.column, f"константа {str(name)!r} уже объявлена"
            )
        self.constants[str(name)] = value

    def reference(self, name):
        """Получить значение ранее объявленной константы."""
        try:
            return self.constants[name]
        except KeyError:
            raise ConfigurationError(
                name.line, name.column, f"неизвестная константа {str(name)!r}"
            ) from None

    def number(self, token):
        """Преобразовать числовой токен в целое число."""
        try:
            return int(token)
        except ValueError:
            raise ConfigurationError(
                token.line, token.column, "слишком длинное число"
            ) from None

    def array(self, *items):
        """Собрать массив в исходном порядке."""
        return list(items)

    def entry(self, name, value):
        """Подготовить поле словаря и позицию его имени."""
        return name, value

    def dictionary(self, *entries):
        """Собрать словарь и сообщить о повторе имени поля."""
        result = {}
        for name, value in entries:
            if name in result:
                raise ConfigurationError(
                    name.line, name.column,
                    f"поле {str(name)!r} задано повторно",
                )
            result[str(name)] = value
        return result


def syntax_error(source, error):
    """Добавить позицию и пояснение к синтаксической ошибке Lark."""
    token = getattr(error, "token", None)
    if token is not None and token.type == "$END":
        line = source.count("\n") + 1
        column = len(source.rsplit("\n", 1)[-1]) + 1
        return ConfigurationError(
            line, column, "синтаксическая ошибка: неожиданный конец файла"
        )

    unexpected = token if token is not None else error.char
    return ConfigurationError(
        error.line,
        error.column,
        "синтаксическая ошибка: неожиданный символ или токен "
        f"{str(unexpected)!r}",
    )


def translate(text):
    """Разобрать конфигурацию и вычислить её корневое значение."""
    try:
        tree = PARSER.parse(text)
        return Evaluator().transform(tree)
    except UnexpectedInput as error:
        raise syntax_error(text, error) from None
    except VisitError as error:
        if isinstance(error.orig_exc, (ConfigurationError, RecursionError)):
            raise error.orig_exc from None
        raise
