"""Модуль описания классов рабочих периодов"""

from datetime import date, datetime, time, timedelta, tzinfo
from typing import Tuple

from .work_period_types import WorkPeriodTypes


class Period:
    """Класс рабочего периода календаря"""

    _row_id: int
    _begin: time
    _finish: time
    _work_period_type: WorkPeriodTypes
    _serial_number: int | None

    def __init__(
        self,
        row_id: int,
        begin: time,
        finish: time,
        work_period_type: WorkPeriodTypes,
        serial_number: int | None = None,
    ):
        self._row_id = row_id
        self._begin = begin
        self._finish = finish
        self._work_period_type = work_period_type
        self._serial_number = serial_number

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора рабочего периода

        Returns:
             int: Идентификатор рабочего периода
        """
        return self._row_id

    @property
    def begin(self) -> time:
        """
        Свойство времени начала периода

        Returns:
            time: Время начала периода
        """
        return self._begin

    @begin.setter
    def begin(self, begin: time) -> None:
        """
        Сеттер времени начала периода

        Args:
            begin (time): Время начала периода

        Returns:
            None
        """
        if isinstance(begin, time):
            self._begin = begin

    @property
    def finish(self) -> time:
        """
        Свойство времени конца периода

        Returns:
            time: Время конца периода
        """
        return self._finish

    @finish.setter
    def finish(self, finish: time) -> None:
        """
        Сеттер времени конца периода

        Args:
            finish (time): Время конца периода

        Returns:
            None
        """
        if isinstance(finish, time):
            self._finish = finish

    @property
    def work_period_type(self) -> WorkPeriodTypes:
        """
        Свойство типа рабочего периода

        Returns:
            WorkPeriodTypes: Тип рабочего периода
        """
        return self._work_period_type

    @property
    def serial_number(self) -> int:
        """
        Свойство кода сортировки периода

        Returns:
            int: Код сортировки
        """
        return self._serial_number

    def datetimes_from_times(
        self, date_of_begin: date, tz: tzinfo, start_datetime_by_schedule: datetime
    ) -> Tuple[datetime, datetime, int]:
        """
        Метод получения даты начала и окончания периода

        Args:
            date_of_begin (date): Дата начала
            tz (tzinfo): Информация о тайм-зоне
            start_datetime_by_schedule (datetime): Отметка о начале рабочего дня

        Returns:
            Tuple[datetime, datetime, int]: Даты начала, дата окончания периода, количество секунд
        """
        max_seconds = 0
        begin = datetime.combine(date_of_begin, self.begin, tz)
        finish = datetime.combine(date_of_begin, self.finish, tz)

        if begin >= finish:
            finish = finish + timedelta(1)

        if start_datetime_by_schedule > begin:
            begin = begin + timedelta(1)
            finish = finish + timedelta(1)

        if self.work_period_type == WorkPeriodTypes.WORK:
            max_seconds = (finish - begin).seconds

        return begin, finish, max_seconds

    def get_seconds(
        self,
        begin: datetime,
        finish: datetime,
        current_date: date,
        start_datetime_by_schedule: datetime,
    ) -> Tuple[int, datetime, date, int]:
        """
        Метод получения рабочего времени, которое работник провел в периоде

        Args:
            begin (datetime): Отметка о начале рабочего дня
            finish (datetime): Отметка о конце рабочего дня
            current_date (date): Текущий день подсчета (для таких случаев, когда периоды переходят на
                следующие дни)
            start_datetime_by_schedule (datetime): Начало смены по календарю

        Returns:
            Tuple:
                - int: Количество секунд
                - period_finish: Окончание периода, для получения самой последней рабочей отметки
                - current_date: Текущая дата подсчета
                - max_seconds: Максимальное кол-во рабочих секунд в периоде
        """
        delta = timedelta()
        p_begin, p_finish, max_seconds = self.datetimes_from_times(
            current_date, begin.tzinfo, start_datetime_by_schedule
        )

        # Если период рабочий, то подсчитывать время
        if self.work_period_type == WorkPeriodTypes.WORK:
            if begin <= p_begin and finish >= p_finish:
                delta = p_finish - p_begin
            elif begin <= p_begin <= finish <= p_finish:
                delta = finish - p_begin
            elif p_begin <= begin <= p_finish <= finish:
                delta = p_finish - begin
            elif begin >= p_begin and finish <= p_finish:
                delta = finish - begin

        return delta.seconds, p_finish, p_finish.date(), max_seconds
