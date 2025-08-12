"""Модуль базовых классов календарей"""

from datetime import date, datetime, time, timedelta
from functools import reduce
from typing import Dict, Iterable, Iterator, List, Self, Tuple, Union
from collections import defaultdict

from ..utils import apply_offset_to_datetime, check_date_between_two_dates
from ..work_day_schedule import WorkDaySchedule
from ..work_period import Period, WorkPeriod, WorkPeriodTypes
from ..work_week_schedule import WorkWeekSchedule
from ..work_weekend import WorkWeekend, WorkWeekendPeriodUnitTypes
from .work_schedule_constant import (
    FORMAT_WEEKDAY_NAME,
    MAX_FINISH_DATE,
    MAX_FINISH_DATE_REVERSE,
    MIN_TIME,
    SECONDS_IN_HOUR,
)
from .work_schedule_types import WorkScheduleTypes


class WorkScheduleOptimized:
    """Базовый класс календаря"""

    _row_id: int
    _name: str
    _work_schedule_type: WorkScheduleTypes
    _cut_time_before: bool
    _work_weekends: List[WorkWeekend] | None
    _using_in_month_table: bool

    def __init__(
        self,
        row_id: int,
        name: str,
        work_schedule_type: WorkScheduleTypes,
        cut_time_before: bool | None = True,
        work_weekends: List[WorkWeekend] | None = None,
        using_in_month_table: bool | None = False,
    ):
        self._row_id = row_id
        self._name = name
        self._work_schedule_type = work_schedule_type
        self._cut_time_before = cut_time_before
        self._work_weekends = work_weekends
        self._using_in_month_table = using_in_month_table
        self._total_hours_by_day: Dict[str, float] = {}
        self._weekday_cache = {}
        self._schedule_cache = None
        self._periods_cache = {}

    def to_dict(self) -> dict:
        """
        Метод для преобразования класса календаря в словарь

        Returns:
            dict: Словарь вида имя поля календаря: значение
        """
        return {
            "name": self._name,
            "work_schedule_type": self._work_schedule_type,
            "cut_time_before": self._cut_time_before,
            "work_weekends": self._work_weekends,
        }

    @property
    def row_id(self) -> int:
        """
        Свойство идентификатора базового календаря

        Returns:
             int: Идентификатор базового календаря
        """
        return self._row_id

    @property
    def name(self) -> str:
        """
        Метод получения свойства имени календаря

        Returns:
            str: Имя календаря
        """
        return self._name

    @property
    def work_schedule_type(self) -> WorkScheduleTypes:
        """
        Метод получения свойства типа календаря

        Returns:
            WorkScheduleTypes: Тип календаря
        """
        return self._work_schedule_type

    @property
    def work_weekends(self) -> List[WorkWeekend] | None:
        """
        Метод получения свойства списка дней-исключений календаря

        Returns:
            List[WorkWeekend] | None: Список дней-исключений календаря
        """
        return self._work_weekends

    @work_weekends.setter
    def work_weekends(self, work_weekends: List[WorkWeekend]) -> None:
        """
        Сеттер календарных исключений для календаря. Используется при парсинге графика SP

        Args:
            work_weekends (List[WorkWeekend]): Список календарных исключений

        Returns:
            None
        """
        self._work_weekends = work_weekends

    @property
    def cut_time_before(self) -> bool:
        """
        Метод получения значения свойства cut_time_before

        Returns:
            bool: Флаг cut_time_before
        """
        return self._cut_time_before

    @property
    def work_week_schedule(self) -> WorkWeekSchedule | None:
        """
        Метод получения значения свойства work_week_schedule

        Returns:
            WorkWeekSchedule | None: Расписание на неделю
        """
        return None

    @property
    def work_days_schedule(self) -> Iterable[WorkDaySchedule] | None:
        """
        Свойство итерируемого объекта дневных расписаний

        Returns:
            Iterable[WorkDaySchedule] | None: Итерируемый объект дневных расписаний
        """
        return None

    @property
    def using_in_month_table(self) -> bool:
        """
        Свойство отображения календаря в табеле. Если календарь отображается в табеле, то он
        не отображается в графике и наоборот

        Returns:
            bool: Флаг отображения календаря в табеле
        """
        return self._using_in_month_table

    @property
    def total_hours_by_day(self) -> Dict[str, float]:
        """
        Свойство общих рабочих часов по дню недели

        Returns:
            Dict[str, float]: Словарь вида - наименование дня недели: общее количество рабочих часов
        """
        return self._total_hours_by_day

    def __eq__(self, rho: Self) -> bool:
        return (
            self._name == rho._name
            and self._work_schedule_type == rho._work_schedule_type
            and self._cut_time_before == rho._cut_time_before
        )

    def __ne__(self, rho: Self):
        return not self == rho

    def __hash__(self):
        return hash(self.row_id)

    def get_schedule_weekend_on_date(self, on_date: datetime) -> Union[WorkWeekend, None]:
        """Получить календарное исключение на день

        Args:
            on_date (datetime): Дата, на которую нужно найти исключение

        Returns:
            Union[WorkWeekend, None]: Календарное исключение
        """
        if not self.work_weekends:
            return None
        for weekend in self.work_weekends:
            if check_date_between_two_dates(on_date, weekend.date_begin, weekend.date_finish):
                return weekend
        return None

    @staticmethod
    def change_work_weekend_dates_by_period_unit(
        work_weekend: WorkWeekend, on_date: date
    ) -> Tuple[datetime, datetime]:
        """
        Вспомогательный метод изменения даты календарного исключения с учетом периода повторений для текущей
        даты

        Args:
            work_weekend (WorkWeekend): Календарное исключение
            on_date (date): Текущая дата, для которой необходимо изменить дату календарного исключения

        Returns:
            Tuple[datetime, datetime]: Измененные даты календарного исключения с учетом периода повторений
        """
        weekend_begin_date = work_weekend.date_begin
        weekend_finish_date = work_weekend.date_finish

        if work_weekend.period_unit and work_weekend.period_value:
            weekend_begin_date_year = on_date.year
            weekend_finish_date_year = on_date.year

            if weekend_begin_date.year != weekend_finish_date.year:
                if (
                    weekend_begin_date.replace(year=on_date.year - 1).date()
                    <= on_date
                    <= weekend_finish_date.replace(year=on_date.year).date()
                ):
                    weekend_begin_date_year -= 1
                elif (
                    weekend_begin_date.replace(year=on_date.year).date()
                    <= on_date
                    <= weekend_finish_date.replace(year=on_date.year + 1).date()
                ):
                    weekend_finish_date_year += 1

            match work_weekend.period_unit:
                case WorkWeekendPeriodUnitTypes.YEAR:
                    weekend_begin_date = weekend_begin_date.replace(year=weekend_begin_date_year)
                    weekend_finish_date = weekend_finish_date.replace(year=weekend_finish_date_year)
                case WorkWeekendPeriodUnitTypes.MONTH:
                    weekend_begin_date_month = on_date.month
                    weekend_finish_date_month = on_date.month

                    if weekend_begin_date.month != weekend_finish_date.month:
                        if (
                            weekend_begin_date.replace(
                                year=(
                                    weekend_begin_date_year - 1
                                    if on_date.month == 1
                                    else weekend_begin_date_year
                                ),
                                month=on_date.month - 1 if on_date.month != 1 else 12,
                            ).date()
                            <= on_date
                            <= weekend_finish_date.replace(
                                year=weekend_finish_date_year, month=on_date.month
                            ).date()
                        ):
                            weekend_begin_date_year = (
                                weekend_begin_date_year - 1
                                if on_date.month == 1
                                else weekend_begin_date_year
                            )
                            weekend_begin_date_month = (
                                weekend_begin_date_month - 1 if on_date.month != 1 else 12
                            )

                        elif (
                            weekend_begin_date.replace(
                                year=weekend_begin_date_year, month=on_date.month
                            ).date()
                            <= on_date
                            <= weekend_finish_date.replace(
                                year=(
                                    weekend_finish_date_year + 1
                                    if on_date.month == 12
                                    else weekend_finish_date_year
                                ),
                                month=on_date.month + 1 if on_date.month != 12 else 1,
                            ).date()
                        ):
                            weekend_finish_date_year = (
                                weekend_finish_date_year + 1
                                if on_date.month == 12
                                else weekend_finish_date_year
                            )
                            weekend_finish_date_month = (
                                weekend_finish_date_month + 1 if on_date.month != 12 else 1
                            )

                    weekend_begin_date = weekend_begin_date.replace(
                        year=weekend_begin_date_year, month=weekend_begin_date_month
                    )
                    weekend_finish_date = weekend_finish_date.replace(
                        year=weekend_finish_date_year, month=weekend_finish_date_month
                    )
                case WorkWeekendPeriodUnitTypes.DAY:
                    weekend_begin_date = weekend_begin_date.replace(
                        year=weekend_begin_date_year,
                        month=on_date.month,
                        day=on_date.day,
                    )
                    weekend_finish_date = weekend_finish_date.replace(
                        year=weekend_finish_date_year,
                        month=on_date.month,
                        day=on_date.day,
                    )

        return weekend_begin_date, weekend_finish_date

    def get_work_weekend_on_date_with_period_unit(self, on_date: date) -> WorkWeekend | None:
        """
        Метод получения календарного исключения на день с учетом периода повторений

        Args:
            on_date (date): Дата, на которую нужно найти исключение

        Returns:
            WorkWeekend | None: Календарное исключение
        """
        work_weekend: WorkWeekend | None = None
        if not self.work_weekends:
            return None

        for weekend in self.work_weekends:
            weekend_begin_datetime, weekend_finish_datetime = self.change_work_weekend_dates_by_period_unit(
                work_weekend=weekend, on_date=on_date
            )

            if weekend_begin_datetime.date() <= on_date <= weekend_finish_datetime.date():
                work_weekend = weekend
                break

        return work_weekend

    def get_work_periods(self, begin_ts: datetime) -> list[WorkPeriod]:
        """Метод получения рабочих периодов на текущий день

        Returns:
            list[WorkPeriod]: Список периодов
        """
        return []

    def check_started_work_shift(
        self,
        last_date_start: datetime,
        tz_offset: int | None = None,
        mark_datetime: datetime | None = None,
    ) -> bool:
        """Метод для проверки уже открытой смены

        Args:
            last_date_start (datetime): Время предыдущей отметки о начале дня
            tz_offset (int | None): Смещение часового пояса. Defaults to None.
            mark_datetime (datetime | None): Время проверяемой отметки. Defaults to None.

        Returns:
            bool: True - есть открытая смена, False - открытой смены нет
        """
        if tz_offset is not None:
            last_date_start = apply_offset_to_datetime(last_date_start, tz_offset)

        time_delta = datetime.now()
        periods = self.get_work_periods(last_date_start)
        start = datetime(
            last_date_start.year,
            last_date_start.month,
            last_date_start.day,
            periods[0].begin.hour,
            periods[0].begin.minute,
        )
        finish = datetime(
            last_date_start.year,
            last_date_start.month,
            last_date_start.day,
            periods[-1].finish.hour,
            periods[-1].finish.minute,
        )
        finish = finish + timedelta(days=1 if periods[0].begin > periods[-1].begin else 0)
        end_day_of_start = datetime(
            year=start.year,
            month=start.month,
            day=start.day,
            hour=0,
            minute=0,
            second=0,
        ) + timedelta(days=1)
        # Либо отметка входит в рабочие промежутки
        # (проверка на тот случай, если смена перетекает в другой день)
        # Либо отметка в тот же день, что и начало смены
        # (такое может быть, если отметится до начала смены)
        if mark_datetime:
            if tz_offset:
                mark_datetime = apply_offset_to_datetime(mark_datetime, tz_offset)
            return (
                (start < mark_datetime < finish)
                or (last_date_start < start and last_date_start < mark_datetime < finish)
                or (mark_datetime < end_day_of_start)
            )
        return (start < time_delta < finish) or (time_delta.date() == start.date())

    def get_work_hours_from_period(self, date_time: datetime) -> float:
        """
        Метод получения рабочих часов периодов календаря

        Args:
            date_time (datetime): Дата на которую нужно получить часы

        Returns:
            float: Количество часов
        """
        seconds = 0.0

        if not (periods := self.get_work_periods(date_time)):
            return seconds

        for period in periods:
            if period.work_period_type == WorkPeriodTypes.WORK:
                p_start = datetime.combine(date_time.date(), period.begin)
                p_finish = datetime.combine(date_time.date(), period.finish)
                if p_start > p_finish:
                    p_finish = p_finish + timedelta(1)
                seconds += (p_finish - p_start).seconds

        return seconds / SECONDS_IN_HOUR

    def collect_exception_borders(
        self,
        current_date: date,
        period_type: WorkPeriodTypes,
        weekend: WorkWeekend,
        clamp_start: datetime,
        clamp_end: datetime,
        weekend_start: datetime,
        weekend_end: datetime,
    ) -> List[Tuple[datetime, int]]:
        
        borders = []
        if not weekend.periods:
            if weekend_start < clamp_end and weekend_end > clamp_start:
                borders.extend([
                    (max(weekend_start, clamp_start), -1),
                    (min(weekend_end, clamp_end), 1)
                ])
            return borders

        for wp in filter(lambda p: p.work_period_type == period_type, weekend.periods):
            wp_start = max(datetime.combine(current_date, wp.begin), clamp_start, weekend_start)
            wp_end = min(
                datetime.combine(current_date + timedelta(days=1) if wp.finish == MIN_TIME else current_date, wp.finish),
                clamp_end,
                weekend_end
            )
            if wp_start < wp_end:
                borders.extend([(wp_start, -1), (wp_end, 1)])
        return borders

    def sweep_periods(
        self,
        period_start: datetime,
        period_end: datetime,
        borders: List[Tuple[datetime, int]]
    ) -> Iterator[Tuple[datetime, datetime]]:
        
        counter = 0
        intervals: List[datetime] = []
        for i, (dt, change) in enumerate(borders):
            counter += change

            if i == 0 and dt > period_start:
                intervals += [period_start, dt]
                continue

            if i == len(borders) - 1 and dt < period_end:
                intervals += [dt, period_end]
                continue

            if counter == 0 or counter == -1:
                intervals.append(dt)

        for i in range(0, len(intervals), 2):
            start, end = intervals[i], intervals[i+1]
            if start < end:
                yield start, end

    def get_periods_with_exceptions(
        self,
        current_date: date,
        start: datetime,
        end: datetime,
        period_type: WorkPeriodTypes,
        weekend: WorkWeekend,
    ) -> Iterator[Tuple[datetime, datetime]]:
        
        
        weekend_start, weekend_end = self.change_work_weekend_dates_by_period_unit(weekend, on_date=current_date)
        exception_periods = self.collect_exception_borders(current_date, period_type, weekend, start, end, weekend_start, weekend_end)

        if not exception_periods:
            yield start, end
            return

        sorted_borders = sorted(exception_periods, key=lambda x: x[0])
        yield from self.sweep_periods(start, end, sorted_borders)

    def get_date_range(self, start_date, finish_date, for_date=None):
        if for_date:
            if not (start_date <= for_date <= finish_date):
                raise ValueError
            return for_date, for_date
        return start_date, finish_date
    
    def get_work_days_schedule(self) -> list[WorkDaySchedule]:
        if self._schedule_cache is None:
            self._schedule_cache = (
                (self.work_week_schedule and self.work_week_schedule.work_days_schedule)
                or self.work_days_schedule
                or []
            )
        return self._schedule_cache

    def get_cached_day_data(self, date: date) -> tuple[str, WorkWeekend | None]:
        if date not in self._weekday_cache:
            day_name = date.strftime(FORMAT_WEEKDAY_NAME).upper()
            weekend = (self.get_work_weekend_on_date_with_period_unit(date) 
                    if self.work_weekends else None)
            self._weekday_cache[date] = (day_name, weekend)
        return self._weekday_cache[date]

    def iterate_over_work_periods(
        self,
        start_datetime: datetime,
        finish_datetime: datetime | None = None,
        for_date: date | None = None,
        period_type: WorkPeriodTypes = WorkPeriodTypes.WORK,
        sorted_periods: bool = False,
        reverse_sorted_periods: bool = False,
    ) -> Iterator[Tuple[datetime, datetime]]:
        """
        Метод позволяющий перебирать последовательность рабочих периодов из заданного временного диапазона

        Args:
            start_datetime (datetime): Время начала периода
            finish_datetime (finish_datetime: datetime | None): Время окончания периода. Defaults to None
            for_date (date | None): Вернуть периоды только на эту дату. Defaults to None
            period_type (WorkPeriodTypes): Вернуть периоды данного типа. Defaults to WorkPeriodTypes.WORK.
            sorted_periods (bool): Флаг сортировки периодов по времени начала. Defaults to False
            reverse_sorted_periods (bool): Флаг обратной сортировки периодов по времени начала.
                Defaults to False

        Returns:
            Iterator[Tuple[datetime, datetime]]: Генератор пар время начала рабочего периода, время окончания
                рабочего периода
        """
        start_date = start_datetime.date()
        finish_date = finish_datetime.date() if finish_datetime else MAX_FINISH_DATE
        finish_time = finish_datetime.time() if finish_datetime else time(23, 59, 59)
        finish_datetime = datetime.combine(finish_date, finish_time)

        work_days_schedule = self.get_work_days_schedule()

        current_date, end_date = self.get_date_range(start_date, finish_date, for_date)

        schedule_lookup = {}
        for schedule in work_days_schedule:
            day_key = schedule.day_on_week.value.upper()
            cache_key = (day_key, period_type, sorted_periods, reverse_sorted_periods)
            
            if cache_key not in self._periods_cache:
                periods = schedule.periods or []
                filtered = [p for p in periods if p.work_period_type == period_type]
                if sorted_periods:
                    filtered = sorted(filtered, key=lambda p: p.begin, reverse=reverse_sorted_periods)
                self._periods_cache[cache_key] = filtered
                
            schedule_lookup[day_key] = self._periods_cache[cache_key]

        while current_date <= end_date:
            day_name, work_weekend = self.get_cached_day_data(current_date)
            periods = schedule_lookup.get(day_name, [])
            for period in periods:
                period_start = datetime(
                    current_date.year, current_date.month, current_date.day,
                    period.begin.hour, period.begin.minute, period.begin.second
                )
                period_finish = datetime(
                    (current_date + timedelta(days=1)).year if period.finish == MIN_TIME else current_date.year,
                    current_date.month, current_date.day,
                    period.finish.hour, period.finish.minute, period.finish.second
                )
                
                first_start = max(period_start, start_datetime)
                first_finish = min(period_finish, finish_datetime)
                
                if first_start >= first_finish:
                    continue
                    
                if work_weekend:
                    yield from self.get_periods_with_exceptions(
                        current_date, first_start, first_finish,
                        period_type, work_weekend
                    )
                else:
                    yield first_start, first_finish

            current_date += timedelta(days=1)

    @staticmethod
    def iterate_over_work_period_intersections(
        work_schedules: Iterable["WorkScheduleOptimized"],
        start_datetime: datetime,
        finish_datetime: datetime | None = None,
        sorted_periods: bool | None = False,
    ) -> Iterator[Tuple[datetime, datetime]]:
        """
        Метод, позволяющий перебирать последовательность пересечений рабочих периодов календарей для
        нескольких расписаний "в прошлое"

        Args:
            work_schedules (Iterable[WorkSchedule]): Итерируемый объект расписаний
            start_datetime (datetime): Время начала периода
            finish_datetime (datetime | None): Время окончания периода. Defaults to None
            sorted_periods (bool | None): Флаг сортировки периодов по времени начала. Defaults to False

        Returns:
            Iterator[Tuple[datetime, datetime]]: Генератор пар время начала пересечения, время
                окончания пересечения рабочих периодов
        """
        if not work_schedules:
            return

        schedules = list(work_schedules)
        if len(schedules) < 2:
            yield from schedules[0].iterate_over_work_periods(start_datetime, finish_datetime)
            return

        end_date = finish_datetime.date() if finish_datetime else MAX_FINISH_DATE
        current_date = start_datetime.date()

        while current_date <= end_date:
            periods_per_schedule = []
            all_have_periods = True
            
            for schedule in schedules:
                periods = list(schedule.iterate_over_work_periods(
                    start_datetime=start_datetime,
                    finish_datetime=finish_datetime,
                    for_date=current_date,
                    sorted_periods=sorted_periods
                ))
                periods_per_schedule.append(periods)
                if not periods:
                    all_have_periods = False
                    break
            
            if not all_have_periods:
                current_date += timedelta(days=1)
                continue

            intersections = periods_per_schedule[0]
            for periods in periods_per_schedule[1:]:
                new_intersections = []
                i = j = 0
                len1, len2 = len(intersections), len(periods)
                
                while i < len1 and j < len2:
                    start1, end1 = intersections[i]
                    start2, end2 = periods[j]
                    
                    intersect_start = max(start1, start2)
                    intersect_end = min(end1, end2)
                    
                    if intersect_start < intersect_end:
                        new_intersections.append((intersect_start, intersect_end))
                    
                    if end1 < end2:
                        i += 1
                    else:
                        j += 1
                
                intersections = new_intersections
                if not intersections:
                    break
            
            yield from intersections
            current_date += timedelta(days=1)

    @staticmethod
    def iterate_over_work_period_intersections_reverse(
        work_schedules: Iterable["WorkScheduleOptimized"],
        start_datetime: datetime,
        finish_datetime: datetime | None = None,
        sorted_periods: bool | None = False,
    ) -> Iterator[Tuple[datetime, datetime]]:
        """
        Метод позволяющий перебирать последовательность пересечений рабочих периодов календарей для
        нескольких расписаний "в прошлое"

        Args:
            work_schedules (Iterable[WorkSchedule]): Итерируемый объект расписаний
            start_datetime (datetime): Время начала периода
            finish_datetime (datetime | None): Время окончания периода, меньше времени начала периода.
                Defaults to None
            sorted_periods (bool | None): Флаг сортировки периодов по времени начала. Defaults to False

        Returns:
            Iterator[Tuple[datetime, datetime]]: Итератор пар времени начала и окончания пересечения рабочих
                периодов
        """
        if not work_schedules:
            return

        finish_datetime = finish_datetime or MAX_FINISH_DATE_REVERSE
        if start_datetime <= finish_datetime:
            return

        current_date = start_datetime.date()
        end_date = finish_datetime.date()

        schedules = list(work_schedules)
        if not schedules:
            return

        while current_date >= end_date:
            periods_generators = [
                ws.iterate_over_work_periods(
                    start_datetime=finish_datetime,
                    finish_datetime=start_datetime,
                    for_date=current_date,
                    sorted_periods=sorted_periods,
                )
                for ws in schedules
            ]

            current_periods = []
            all_have_periods = True
            for gen in periods_generators:
                try:
                    current_periods.append(next(gen))
                except StopIteration:
                    all_have_periods = False
                    break

            if not all_have_periods:
                current_date -= timedelta(days=1)
                continue

            while all_have_periods:
                max_start = max(p[0] for p in current_periods)
                min_end = min(p[1] for p in current_periods)

                if max_start < min_end:
                    yield (max_start, min_end)

                min_end_idx = min(
                    range(len(current_periods)),
                    key=lambda i: current_periods[i][1]
                )
                try:
                    current_periods[min_end_idx] = next(periods_generators[min_end_idx])
                except StopIteration:
                    all_have_periods = False

            current_date -= timedelta(days=1)
