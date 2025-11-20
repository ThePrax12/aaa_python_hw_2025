"""
Модуль для работы с динамическими атрибутами объекта (объявления).
"""

import json
import keyword
from typing import Dict, Any


class ColorizeMixin:
    """
    Миксин для добавления цветного вывода строкового представления.
    """

    repr_color_code = 37

    def __str__(self) -> str:
        """
        Возвращает цветную строку, основанную на результате __str__
        родительского класса.
        """
        base_str = super().__str__()
        return f"\033[{self.repr_color_code}m{base_str}\033[0m"


class PreAdvert:
    """
    Базовый класс для преобразования данных из словаря в атрибуты объекта.
    """

    def __init__(self, dictionary: Dict[str, Any]) -> None:
        """
        Инициализирует объект, присваивая атрибуты из словаря.

        Вложенные словари превращаются в PreAdvert, а ключевые слова
        Python получают суффикс '_'.
        """
        for key, value in dictionary.items():
            if isinstance(value, dict):
                value = PreAdvert(value)
            if keyword.iskeyword(key):
                key += "_"
            setattr(self, key, value)

    def __str__(self) -> str:
        """
        Базовое строковое представление объекта.

        Для объявления (Advert) ожидаемый формат:
        'title | price'.
        Для вложенных объектов (location и т.п.) — словарь атрибутов.
        """
        title = getattr(self, "title", "")
        price = getattr(self, "price", None) if hasattr(self, "price") else None

        if title and price is not None:
            return f"{title} | {price} ₽"

        return str(self.__dict__)


class Advert(ColorizeMixin, PreAdvert):
    """
    Класс для обработки объявления с заголовком, ценой и другими данными.
    Наследует функциональность от ColorizeMixin и PreAdvert.
    """

    repr_color_code = 33

    def __init__(self, dictionary: Dict[str, Any]) -> None:
        """
        Инициализирует объект. Проверяет цену и наличие заголовка.

        Args:
            dictionary (Dict[str, Any]): Словарь с данными для объявления.

        Raises:
            ValueError: Если цена меньше 0 или отсутствует обязательный
                        атрибут "title".
        """
        if "title" not in dictionary:
            raise ValueError("title - required attribute")

        raw_price = dictionary.get("price", 0)

        data = dict(dictionary)
        data.pop("price", None)
        super().__init__(data)

        self._price = 0
        self.price = raw_price

    @property
    def price(self) -> int:
        """
        Возвращает цену в объявлении.

        Returns:
            int: Цена.
        """
        return self._price

    @price.setter
    def price(self, new_value: int) -> None:
        """
        Устанавливает цену объявления. Проверяет, что она не меньше 0.

        Args:
            new_value (int): Новая цена объявления.

        Raises:
            ValueError: Если цена меньше 0.
        """
        if new_value < 0:
            raise ValueError("must be >= 0")
        self._price = new_value


if __name__ == "__main__":
    LESSON_STR = """{
        "title": "python",
        "price": 3,
        "location": {
            "address": "город Москва, Лесная, 7",
            "metro_stations": ["Белорусская"],
            "class": 123
        }
    }"""

    DOG_STR = (
        "{"
        '  "title": "Вельш-корги",'
        '  "price": 1000,'
        '  "class": "dogs",'
        '  "location": {'
        '    "address": "сельское поселение Ельдигинское, '
        'поселок санатория Тишково, 25"'
        "  }"
        "}"
    )

    lesson = json.loads(LESSON_STR)
    dg = json.loads(DOG_STR)

    a = Advert(lesson)
    print(a.price)
    a.price = 100
    print(a.price)
    print(a)

    b = Advert(dg)
    print(b.price)
    print(b)
    print(b.class_)
    print(a.location.address)
