"""Модуль описания классов рабочих недель"""

from typing import List

from ..work_day_schedule import WorkDaySchedule


class WorkWeekSchedule:
    """Класс рабочей недели"""

    _row_id: int
    _name: str
    _work_days_schedule: List[WorkDaySchedule] | None

    def __init__(
        self,
        row_id: int,
        name: str,
        work_days_schedule: List[WorkDaySchedule] | None = None,
    ):
        self._row_id = row_id
        self._name = name
        self._work_days_schedule = work_days_schedule

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора рабочей недели

        Returns:
             int: Идентификатор рабочей недели
        """
        return self._row_id

    @property
    def name(self) -> str:
        """
        Свойство названия рабочей недели

        Returns:
            str: Название рабочей недели
        """
        return self._name

    @property
    def work_days_schedule(self) -> List[WorkDaySchedule] | None:
        """
        Свойство списка дней рабочей недели

        Returns:
            List[WorkDaySchedule] | None: Список дней рабочей недели
        """
        return self._work_days_schedule

    def __hash__(self):
        return hash(self.row_id)
