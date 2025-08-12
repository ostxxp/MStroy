"""Модуль описания метода установки"""

from setuptools import find_packages, setup

setup(
    name="work-schedule-lib",
    version="0.1.11",
    description="Библиотека с логикой рабочих расписаний",
    author="MStroy",
    packages=["work_schedule_lib"] + ["work_schedule_lib." + pkg for pkg in find_packages()],
    package_dir={"work_schedule_lib": "."},
    python_requires=">=3.10",
    install_requires=[
        "pytz>=2020.1",
    ],
)