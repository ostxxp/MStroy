"""Модуль вспомогательных методов для работы с датами"""

from datetime import date, datetime, timedelta

from pytz import utc


def check_date_between_two_dates(
    date_to_check: datetime | date,
    begin: datetime | date,
    finish: datetime | date,
    only_date: bool = True,
    include: bool = True,
) -> bool:
    """
    Метод проверки вхождения Даты | Даты и времени между двух Дат | Дат и времени

    Args:
        date_to_check (datetime | date): Дата | Дата и время которую необходимо проверить
        begin (datetime | date): Дата | Дата и время начала промежутка
        finish (datetime | date): Дата | Дата и время конца промежутка
        only_date (bool): Флаг проверки только даты. Defaults to True.
        include (bool): Флаг включения пограничных дат. Defaults to True.

    Returns:
        bool: Результат проверки вхождения Даты | Даты и времени между двух Дат | Дат и времени
    """
    if only_date:
        date_to_check = date_to_check.date() if isinstance(date_to_check, datetime) else date_to_check
        begin = begin.date() if isinstance(begin, datetime) else begin
        finish = finish.date() if isinstance(finish, datetime) else finish

    return begin <= date_to_check <= finish if include else begin < date_to_check < finish


def apply_offset_to_datetime(dt: datetime, offset: int) -> datetime:
    """Выполняет смещение по разнице часовых поясов, приводит к определенной timezone

    Args:
        dt (datetime): время и дата которое надо перевести в другой часовой пояс
        offset (int): часовой пояс в минутах

    Returns:
        datetime: время и дата без часового пояса
    """
    return dt.astimezone(utc).replace(tzinfo=None) + timedelta(minutes=offset)
