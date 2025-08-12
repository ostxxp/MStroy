"""Модуль описания классов периодов календарных исключений"""

from datetime import time

from ..work_period import Period, WorkPeriodTypes


class WorkWeekendPeriod(Period):
    """Класс периода календарного исключения"""

    _row_id: int
    _work_weekend_id: int | None

    def __init__(
        self,
        row_id: int,
        begin: time,
        finish: time,
        work_period_type: WorkPeriodTypes,
        serial_number: int | None = None,
        work_weekend_id: int | None = None,
    ):
        self._row_id = row_id
        self._work_weekend_id = work_weekend_id

        super().__init__(
            row_id=row_id,
            begin=begin,
            finish=finish,
            work_period_type=work_period_type,
            serial_number=serial_number,
        )

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора периода календарного исключения

        Returns:
             int: Идентификатор периода календарного исключения
        """
        return self._row_id

    @property
    def work_weekend_id(self) -> int | None:
        """
        Свойство идентификатора календарного исключения

        Returns:
            int | None: Идентификатор календарного исключения
        """
        return self._work_weekend_id
