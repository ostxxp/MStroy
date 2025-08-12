"""Модуль описания перечислений типов рабочих дней"""

from enum import Enum


class DaysOnWeek(Enum):
    """Класс перечисление типов рабочих дней"""

    MONDAY = "Понедельник"
    TUESDAY = "Вторник"
    WEDNESDAY = "Среда"
    THURSDAY = "Четверг"
    FRIDAY = "Пятница"
    SATURDAY = "Суббота"
    SUNDAY = "Воскресенье"
