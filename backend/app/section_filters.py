from typing import Any, Mapping


def filter_sections(
    rows: list[Mapping[str, Any]],
    *,
    course_code: str | None = None,
    available_only: bool = False,
) -> list[Mapping[str, Any]]:
    code = (course_code or "").strip().upper()
    return [
        row for row in rows
        if (not code or str(row["course_code"]).upper() == code)
        and (not available_only or int(row["remaining"]) > 0)
    ]
