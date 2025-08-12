"""Модуль описания классов периодов дня рабочего расписания"""

from datetime import time

from .period import Period
from .work_period_types import WorkPeriodTypes


class WorkPeriod(Period):
    """Класс периода дня рабочего расписания"""

    _row_id: int
    _work_day_schedule_id: int | None

    def __init__(
        self,
        row_id: int,
        begin: time,
        finish: time,
        work_period_type: WorkPeriodTypes,
        serial_number: int | None = None,
        work_day_schedule_id: int | None = None,
    ):
        self._row_id = row_id
        self._work_day_schedule_id = work_day_schedule_id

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
        Свойство идентификатора периода дня рабочего расписания

        Returns:
             int: Идентификатор периода дня рабочего расписания
        """
        return self._row_id

    @property
    def work_day_schedule_id(self) -> int | None:
        """
        Свойство идентификатора дня рабочего расписания

        Returns:
            int | None: Идентификатор дня рабочего расписания
        """
        return self._work_day_schedule_id

    def __hash__(self):
        return hash(self.row_id)
