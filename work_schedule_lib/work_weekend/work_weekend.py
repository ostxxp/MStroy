"""Модуль описания классов календарных исключений"""

from datetime import datetime
from typing import List

from ..work_weekend_period import WorkWeekendPeriod
from .work_weekend_period_unit_types import WorkWeekendPeriodUnitTypes


class WorkWeekend:
    """Класс календарного исключения"""

    _row_id: int
    _name: str
    _date_begin: datetime
    _date_finish: datetime
    _periods: List[WorkWeekendPeriod] | None
    _period_unit: WorkWeekendPeriodUnitTypes | None
    _period_value: int | None

    def __init__(
        self,
        row_id: int,
        name: str,
        date_begin: datetime,
        date_finish: datetime,
        periods: List[WorkWeekendPeriod] | None = None,
        period_unit: WorkWeekendPeriodUnitTypes | None = None,
        period_value: int | None = None,
    ):
        self._row_id = row_id
        self._name = name
        self._date_begin = date_begin
        self._date_finish = date_finish
        self._periods = periods
        self._period_unit = period_unit
        self._period_value = period_value

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора календарного исключения

        Returns:
             int: Идентификатор календарного исключения
        """
        return self._row_id

    @property
    def name(self) -> str:
        """
        Свойство наименования календарного исключения

        Returns:
            str: Наименование календарного исключения
        """
        return self._name

    @property
    def date_begin(self) -> datetime:
        """
        Свойство даты и времени начала календарного исключения

        Returns:
            datetime: Дата и время начала календарного исключения
        """
        return self._date_begin

    @property
    def date_finish(self) -> datetime:
        """
        Свойство даты и времени окончания календарного исключения

        Returns:
            datetime: Дата и время окончания календарного исключения
        """
        return self._date_finish

    @property
    def periods(self) -> List[WorkWeekendPeriod] | None:
        """
        Свойство периодов календарного исключения

        Returns:
            List[WorkWeekendPeriod] | None: Список периодов календарного исключения
        """
        return self._periods

    @property
    def period_unit(self) -> WorkWeekendPeriodUnitTypes | None:
        """
        Свойство единиц периода повторения календарного исключения

        Returns:
            WorkWeekendPeriodUnitTypes | None: Единица периода повторения календарного исключения
        """
        return self._period_unit

    @property
    def period_value(self) -> int | None:
        """
        Свойство значения периода повторения

        Returns:
            int | None: Значение периода повторений
        """
        return self._period_value
