"""Модуль описания перечислений периодов рабочего дня"""

from enum import Enum


class WorkPeriodTypes(Enum):
    """Класс перечисление периодов рабочего дня"""

    WORK = "Работа"
    BREAK = "Перерыв"
    LUNCH = "Обед"
