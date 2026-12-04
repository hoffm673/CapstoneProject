import os
import re
import sys
import csv
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Capstone.settings')
django.setup()

from main.models import Course
# To run this script for a different course sheet -> python import_courses.py <path_to_csv>
# Expected columns: Course Code, Major, Course Title, Course Credits, Course Description


def parse_course(val):
    s = str(val).strip()
    if re.match(r'^\d+\s*[-–]\s*\d+$', s):
        return None
    try:
        return int(float(s))
    except (ValueError, TypeError):
        return None


def clean(val):
    """Strip whitespace; treat empty cells as None."""
    if val is None:
        return None
    s = str(val).strip()
    return s or None


def import_courses(path):
    imported = 0
    skipped = []

    # utf-8-sig removes the hidden BOM character Excel adds to the start of CSV files
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header row

        for row in reader:
            row = (row + [None] * 5)[:5]  # pad short rows so indexing never fails

            code = clean(row[0])          # Column A: Course Code
            major = clean(row[1])         # Column B: Major
            title = clean(row[2])         # Column C: Course Title
            credits_raw = clean(row[3])   # Column D: Course Credits
            description = clean(row[4])   # Column E: Course Description

            if code is None or title is None:
                continue

            credits = parse_course(credits_raw)

            if credits is None:
                skipped.append((code, title, credits_raw))
                continue

            Course.objects.update_or_create(
                course_code=code,
                defaults={
                    'course_name': title,
                    'course_credits': credits,
                    'course_details': description or '',
                    'major': major or '',
                }
            )

            imported += 1

    print(f"Imported {imported} courses.")
    print(f"Skipped {len(skipped)} courses with credit ranges:")

    for code, title, raw in skipped:
        print(f"  {code} - {title} (credits: {raw!r})")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python import_courses.py path/to/courses.csv")
        sys.exit(1)
    import_courses(sys.argv[1])
