"""Модуль описания класса расписания на день"""

from typing import List

from ..work_period import WorkPeriod, WorkPeriodTypes
from .days_on_week import DaysOnWeek
from .shift_types import ShiftTypes


class WorkDaySchedule:
    """Класс расписания на день"""

    _row_id: int
    _name: str
    _shift: ShiftTypes | None
    _day_on_week: DaysOnWeek | None
    _periods: List[WorkPeriod] | None
    _total_hours: float

    def __init__(
        self,
        row_id: int,
        name: str,
        shift: ShiftTypes | None = None,
        day_on_week: DaysOnWeek | None = None,
        periods: List[WorkPeriod] | None = None,
    ):
        self._row_id = row_id
        self._name = name
        self._shift = shift
        self._day_on_week = day_on_week
        self._periods = periods

        self._total_hours = 0
        for period in periods or []:
            if period.work_period_type == WorkPeriodTypes.WORK:
                self._total_hours += self._get_period_duration_hours(period)

    @staticmethod
    def _get_period_duration_hours(period: WorkPeriod) -> float:
        """
        Вспомогательный метод получения продолжительности периода

        Args:
            period (WorkPeriod): Период

        Returns:
            float: Количество часов
        """
        begin_minutes = period.begin.hour * 60.0 + period.begin.minute
        finish_minutes = period.finish.hour * 60.0 + period.finish.minute

        if finish_minutes <= begin_minutes and period.finish.hour == 0:
            finish_minutes += 24 * 60.0

        return (finish_minutes - begin_minutes) / 60.0

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора расписания на день

        Returns:
             int: Идентификатор расписания на день
        """
        return self._row_id

    @property
    def name(self) -> str:
        """
        Свойство названия расписания

        Returns:
            str: Имя расписания
        """
        return self._name

    @property
    def shift(self) -> ShiftTypes | None:
        """
        Свойство смены расписания

        Returns:
            ShiftTypes | None: Смена
        """
        return self._shift

    @property
    def day_on_week(self) -> DaysOnWeek | None:
        """
        Свойство дня недели расписания

        Returns:
            DaysOnWeek | None: День недели
        """
        return self._day_on_week

    @property
    def periods(self) -> List[WorkPeriod] | None:
        """
        Свойства списка периодов расписания

        Returns:
            List[WorkPeriod] | None: Список периодов
        """
        return self._periods

    @periods.setter
    def periods(self, value: List[WorkPeriod] | None = None) -> None:
        """
        Сеттер периодов расписания

        Args:
            value (List[WorkPeriod] | None): Список периодов

        Returns:
            None
        """
        if value is None:
            value = []

        self._periods = list(filter(lambda period: isinstance(period, WorkPeriod), value))

    @property
    def total_hours(self) -> float:
        """
        Свойство общего количества часов расписания

        Returns:
            float: Общее количество часов
        """
        return self._total_hours

    def __hash__(self):
        return hash(self.row_id)
