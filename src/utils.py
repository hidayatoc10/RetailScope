"""Format presentasi sederhana untuk antarmuka berbahasa Indonesia."""

MONTHS = ("Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember")


def format_month(value) -> str:
    return f"{MONTHS[value.month - 1]} {value.year}"
