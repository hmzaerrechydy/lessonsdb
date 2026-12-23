import json
from pathlib import Path
from django.http import FileResponse, Http404
from django.shortcuts import render

LESSONS_ROOT = Path(__file__).resolve().parent / "lesson_folders"


def get_all_lessons():
    lessons = []
    if not LESSONS_ROOT.exists():
        return lessons

    for folder in sorted(LESSONS_ROOT.iterdir()):
        html_file = folder / "index.html"
        meta_file = folder / "meta.json"
        if folder.is_dir() and html_file.exists():
            meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
            lessons.append({
                "slug": folder.name,
                "title": meta.get("title", folder.name.replace("-", " ").title()),
                "level": meta.get("level", "All Levels"),
                "summary": meta.get("summary", ""),
                "tags": meta.get("tags", []),
            })
    return lessons


def lesson_list(request):
    query = request.GET.get("q", "").strip().lower()
    lessons = get_all_lessons()

    if query:
        lessons = [
            l for l in lessons
            if query in l["title"].lower()
            or query in l["summary"].lower()
            or query in l["level"].lower()
            or any(query in t.lower() for t in l["tags"])
        ]

    return render(request, "lessonsdb/lesson_list.html", {
        "lessons": lessons,
        "query": request.GET.get("q", ""),
    })


def lesson_detail(request, slug):
    lesson_dir = (LESSONS_ROOT / slug).resolve()
    if lesson_dir.parent != LESSONS_ROOT.resolve():
        raise Http404("Lesson not found")

    html_file = lesson_dir / "index.html"
    meta_file = lesson_dir / "meta.json"
    if not html_file.is_file():
        raise Http404("Lesson not found")

    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    return render(request, "lessonsdb/lesson_detail.html", {
        "title": meta.get("title", slug.replace("-", " ").title()),
        "lesson_html": html_file.read_text(encoding="utf-8"),
    })


def lesson_asset(request, slug, filename):
    """Serve a file (image, audio, etc.) stored inside a lesson folder."""
    lesson_dir = (LESSONS_ROOT / slug).resolve()
    if lesson_dir.parent != LESSONS_ROOT.resolve():
        raise Http404("Lesson not found")

    file_path = (lesson_dir / filename).resolve()
    if not file_path.is_relative_to(lesson_dir) or not file_path.is_file():
        raise Http404("File not found")

    return FileResponse(open(file_path, "rb"))
