"""
work_schedule_lib - Библиотека с логикой рабочих графиков

Эта библиотека предоставляет инструменты для работы с рабочими графиками,
периодами, днями недели и другими связанными с расписанием сущностями.
"""

__version__ = "0.1.11"
__author__ = "MStroy"

from locale import LC_ALL, getdefaultlocale, setlocale
from platform import system

from .work_day_schedule import DaysOnWeek, ShiftTypes, WorkDaySchedule
from .work_period import Period, WorkPeriod, WorkPeriodTypes
from .work_schedule import WorkSchedule, WorkScheduleTypes
from .work_week_schedule import WorkWeekSchedule
from .work_weekend import WorkWeekend, WorkWeekendPeriodUnitTypes
from .work_weekend_period import WorkWeekendPeriod

RU_LOCALE = "ru_RU" if system() == "Windows" else "ru_RU.UTF-8"
DEFAULT_LOCALE = getdefaultlocale()[0] if system() == "Windows" else ".".join(getdefaultlocale())
setlocale(LC_ALL, RU_LOCALE)

__all__ = [
    # Work Day Schedule
    "DaysOnWeek",
    "ShiftTypes",
    "WorkDaySchedule",
    # Work Period
    "Period",
    "WorkPeriod",
    "WorkPeriodTypes",
    # Work Schedule
    "WorkSchedule",
    "WorkScheduleTypes",
    # Work Week Schedule
    "WorkWeekSchedule",
    # Work Weekend
    "WorkWeekend",
    "WorkWeekendPeriodUnitTypes",
    # Work Weekend Period
    "WorkWeekendPeriod",
]
