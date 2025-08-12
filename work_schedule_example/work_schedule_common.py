from typing import List

from work_schedule_lib import WorkSchedule, WorkWeekSchedule, WorkWeekend, WorkScheduleTypes
from work_schedule_lib.work_schedule.work_schedule_optimized import WorkScheduleOptimized


class WorkScheduleCommon(WorkScheduleOptimized):
    """Класс описания рабочего календаря"""

    _work_week_schedule: WorkWeekSchedule | None

    def __init__(
        self,
        row_id: int,
        name: str,
        work_weekends: List[WorkWeekend] | None = None,
        work_week_schedule: WorkWeekSchedule | None = None,
    ):
        self._work_week_schedule = work_week_schedule

        super().__init__(
            row_id=row_id,
            name=name,
            work_schedule_type=WorkScheduleTypes.COMMON,
            work_weekends=work_weekends,
        )

    @property
    def work_week_schedule(self) -> WorkWeekSchedule | None:
        """
        Свойство рабочего расписания недели

        Returns:
            WorkWeekSchedule | None: Рабочее расписание на неделю
        """
        return self._work_week_schedule

    @work_week_schedule.setter
    def work_week_schedule(self, val: WorkWeekSchedule | None) -> None:
        """
        Сеттер для рабочего расписания недели

        Args:
            val (WorkWeekSchedule): Объект рабочего расписания на неделю

        Returns:
            None
        """
        self._work_week_schedule = val
