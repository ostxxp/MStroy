import datetime
import time
import psutil
import os
import gc
from tqdm import tqdm
from typing import List, Tuple, Iterator
from functools import reduce

from work_schedule_lib import (
    WorkWeekSchedule,
    WorkDaySchedule,
    ShiftTypes,
    DaysOnWeek,
    WorkPeriod,
    WorkPeriodTypes,
)
from work_schedule_common import WorkScheduleCommon

MAX_FINISH_DATE = datetime.date(9999, 12, 31)
MAX_FINISH_DATE_REVERSE = datetime.date(1, 1, 1)

def get_day_schedule(day_on_week: DaysOnWeek) -> WorkDaySchedule:
    return WorkDaySchedule(
        row_id=1,
        name=f"Рабочий день {day_on_week.value}",
        shift=ShiftTypes.DAY,
        day_on_week=day_on_week,
        periods=[
            WorkPeriod(
                row_id=1,
                begin=datetime.time(hour=8),
                finish=datetime.time(hour=12),
                work_period_type=WorkPeriodTypes.WORK,
            ),
            WorkPeriod(
                row_id=2,
                begin=datetime.time(hour=12),
                finish=datetime.time(hour=13),
                work_period_type=WorkPeriodTypes.LUNCH,
            ),
            WorkPeriod(
                row_id=3,
                begin=datetime.time(hour=13),
                finish=datetime.time(hour=17),
                work_period_type=WorkPeriodTypes.WORK,
            ),
        ],
    )

def create_schedules() -> Tuple[WorkScheduleCommon, WorkScheduleCommon]:
    work_days = (DaysOnWeek.MONDAY, DaysOnWeek.TUESDAY, DaysOnWeek.WEDNESDAY, 
                DaysOnWeek.THURSDAY, DaysOnWeek.FRIDAY)
    
    schedule1 = WorkScheduleCommon(
        row_id=1,
        name="Основное расписание (8:00-17:00)",
        work_week_schedule=WorkWeekSchedule(
            row_id=1,
            name="5-дневка",
            work_days_schedule=[get_day_schedule(day) for day in work_days]
        )
    )
    
    schedule2 = WorkScheduleCommon(
        row_id=2,
        name="Второе расписание (10:00-15:00)",
        work_week_schedule=WorkWeekSchedule(
            row_id=2,
            name="Пересекающееся",
            work_days_schedule=[
                WorkDaySchedule(
                    row_id=10,
                    name="Пересекающийся день",
                    shift=ShiftTypes.DAY,
                    day_on_week=day,
                    periods=[
                        WorkPeriod(
                            row_id=10,
                            begin=datetime.time(hour=10),
                            finish=datetime.time(hour=15),
                            work_period_type=WorkPeriodTypes.WORK,
                        )
                    ]
                ) for day in work_days
            ]
        )
    )
    
    return schedule1, schedule2

def benchmark_operations(schedules: List[WorkScheduleCommon]):
    start_dt = datetime.datetime(2023, 1, 1)
    end_dt = datetime.datetime(2025, 1, 1)
    ops_count = 10000


    # Не запускать 3 метода одновременно для корректного подсчета использования памяти, можно только 1 за раз

    # iterate_over_work_periods
    benchmark_start_time = time.time()
    initial_mem = memory_usage_mb()
    print("=== Расчет рабочих часов основного расписания ===")
    total_work_seconds = 0.0
    for _ in tqdm(range(ops_count), desc="Processing"):
        work_seconds = sum(
            (finish - start).total_seconds()
            for start, finish in schedules[0].iterate_over_work_periods(start_dt, end_dt)
        )
        total_work_seconds += work_seconds
    print(f"Итого часов: {total_work_seconds/3600:.2f}\n")

    benchmark_total_time = time.time() - benchmark_start_time
    print(f"Общее время выполнения: {benchmark_total_time:.2f} секунд")
    print(f"Использование памяти: {memory_usage_mb() - initial_mem:.2f} MB")

    
    # iterate_over_work_period_intersections
    # benchmark_start_time = time.time()
    
    # initial_mem = memory_usage_mb()
    # print("=== Расчет часов пересечения расписаний ===")
    # total_intersection_seconds = 0.0
    # for _ in tqdm(range(ops_count), desc="Processing intersections"):
    #     intersection_seconds = sum(
    #         (finish - start).total_seconds()
    #         for start, finish in WorkScheduleCommon.iterate_over_work_period_intersections(
    #             schedules, start_dt, end_dt)
    #     )
    #     total_intersection_seconds += intersection_seconds
    # print(f"Итого часов пересечений: {total_intersection_seconds/3600:.2f}\n")
    
    # benchmark_total_time = time.time() - benchmark_start_time
    # print(f"Общее время выполнения: {benchmark_total_time:.2f} секунд")
    # print(f"Использование памяти: {memory_usage_mb() - initial_mem:.2f} MB")

    
    # iterate_over_work_period_intersections_reverse
    # benchmark_start_time = time.time()
    
    # initial_mem = memory_usage_mb()
    # print("=== Тестирование расчета обратных пересечений ===")
    # total_reverse_seconds = 0.0
    # for _ in tqdm(range(ops_count), desc="Processing reverse intersections"):
    #     reverse_seconds = sum(
    #         (finish - start).total_seconds()
    #         for start, finish in WorkScheduleCommon.iterate_over_work_period_intersections_reverse(
    #             schedules, end_dt, start_dt)
    #     )
    #     total_reverse_seconds += reverse_seconds
    # print(f"Итого часов обратных пересечений: {total_reverse_seconds/3600:.2f}\n")

    # benchmark_total_time = time.time() - benchmark_start_time
    # print(f"Общее время выполнения: {benchmark_total_time:.2f} секунд")
    # print(f"Использование памяти: {memory_usage_mb() - initial_mem:.2f} MB")

def memory_usage_mb() -> float:
    gc.collect()
    return psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024

if __name__ == '__main__':
    schedule1, schedule2 = create_schedules()
    benchmark_operations([schedule1, schedule2])
    final_mem = memory_usage_mb()