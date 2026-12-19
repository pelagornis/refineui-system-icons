#!/usr/bin/env python3
"""Generate Android RefineUIIcons from library vector drawables.

Mirrors iOS `RefineUIIcons`: a typed icon value instead of raw `R.drawable` IDs.
Chrome aliases (`Search` → `Search24Regular`) match RefineUI's short names.

The full catalog is emitted as `RefineUIIcons.Companion` extensions split across
files so the JVM class-size limit is not exceeded. Call sites still write
`RefineUIIcons.Search24Regular`.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB_DRAWABLE = ROOT / "android" / "library" / "src" / "main" / "res" / "drawable"
OUT_DIR = (
    ROOT
    / "android"
    / "library"
    / "src"
    / "main"
    / "java"
    / "com"
    / "pelagornis"
    / "refineui"
    / "icons"
)
CATALOG_CHUNK = 400

STEM_RE = __import__("re").compile(r"^(?!ic_refineui_)([a-z][a-z0-9_]*)_(16|20|24|28|32|48)_(regular|filled)$")

# Short names used by RefineUI chrome. Values are 24 pt, matching iOS aliases.
CHROME_ALIASES: list[tuple[str, str]] = [
    ("Add", "add_24_regular"),
    ("Dismiss", "dismiss_24_regular"),
    ("Search", "search_24_regular"),
    ("Settings", "settings_24_regular"),
    ("ChevronRight", "chevron_right_24_regular"),
    ("ChevronLeft", "chevron_left_24_regular"),
    ("ChevronDown", "chevron_down_24_regular"),
    ("ChevronUp", "chevron_up_24_regular"),
    ("Checkmark", "checkmark_24_regular"),
    ("Info", "info_24_regular"),
    ("Warning", "warning_24_regular"),
    ("ErrorCircle", "error_circle_24_regular"),
    ("DismissCircle", "dismiss_circle_24_regular"),
    ("QuestionCircle", "question_circle_24_regular"),
    ("Delete", "delete_24_regular"),
    ("Edit", "edit_24_regular"),
    ("Copy", "copy_24_regular"),
    ("Share", "share_24_regular"),
    ("MoreHorizontal", "more_horizontal_24_regular"),
    ("Filter", "filter_24_regular"),
    ("Calendar", "calendar_24_regular"),
    ("Clock", "clock_24_regular"),
    ("Person", "person_24_regular"),
    ("Folder", "folder_24_regular"),
    ("Document", "document_24_regular"),
    ("Home", "home_24_regular"),
    ("Star", "star_24_regular"),
    ("Heart", "heart_24_regular"),
    ("HeartBroken", "heart_broken_24_regular"),
    ("Bookmark", "bookmark_24_regular"),
    ("Mail", "mail_24_regular"),
    ("Alert", "alert_24_regular"),
    ("LockClosed", "lock_closed_24_regular"),
    ("Cloud", "cloud_24_regular"),
    ("Eye", "eye_24_regular"),
    ("EyeOff", "eye_off_24_regular"),
    ("Open", "open_24_regular"),
    ("Grid", "grid_24_regular"),
    ("PaintBrush", "paint_brush_24_regular"),
    ("Text", "text_24_regular"),
    ("Accessibility", "accessibility_24_regular"),
    ("Layer", "layer_24_regular"),
    ("Keyboard", "keyboard_24_regular"),
    ("KeyboardCommand", "keyboard_command_24_regular"),
    ("PanelLeft", "panel_left_24_regular"),
    ("Board", "board_24_regular"),
    ("Database", "database_24_regular"),
    ("Chart", "chart_24_regular"),
    ("Tag", "tag_24_regular"),
    ("Send", "send_24_regular"),
    ("Toolbox", "toolbox_24_regular"),
    ("Navigation", "navigation_24_regular"),
    ("CheckmarkFilled", "checkmark_24_filled"),
    ("InfoFilled", "info_24_filled"),
    ("WarningFilled", "warning_24_filled"),
    ("ErrorCircleFilled", "error_circle_24_filled"),
    ("DismissCircleFilled", "dismiss_circle_24_filled"),
    ("StarFilled", "star_24_filled"),
    ("HeartFilled", "heart_24_filled"),
    ("HeartBrokenFilled", "heart_broken_24_filled"),
    ("CircleFilled", "circle_24_filled"),
    ("GridFilled", "grid_24_filled"),
    ("BoardFilled", "board_24_filled"),
    ("SettingsFilled", "settings_24_filled"),
    ("HomeFilled", "home_24_filled"),
    ("PersonFilled", "person_24_filled"),
    ("SearchFilled", "search_24_filled"),
    ("AlertFilled", "alert_24_filled"),
    ("FolderFilled", "folder_24_filled"),
    ("DocumentFilled", "document_24_filled"),
    ("MailFilled", "mail_24_filled"),
    ("CalendarFilled", "calendar_24_filled"),
    ("ChartFilled", "chart_24_filled"),
    ("NavigationFilled", "navigation_24_filled"),
    ("TagFilled", "tag_24_filled"),
    ("BookmarkFilled", "bookmark_24_filled"),
]

FILLED_COUNTERPARTS = [
    "grid_24_regular",
    "board_24_regular",
    "settings_24_regular",
    "home_24_regular",
    "person_24_regular",
    "search_24_regular",
    "alert_24_regular",
    "folder_24_regular",
    "document_24_regular",
    "mail_24_regular",
    "calendar_24_regular",
    "chart_24_regular",
    "navigation_24_regular",
    "tag_24_regular",
    "bookmark_24_regular",
    "star_24_regular",
    "heart_24_regular",
    "heart_broken_24_regular",
    "checkmark_24_regular",
    "info_24_regular",
    "warning_24_regular",
    "error_circle_24_regular",
    "dismiss_circle_24_regular",
]


def pascal_case(stem: str) -> str:
    return "".join(part.capitalize() for part in stem.split("_") if part)


def load_stems() -> list[str]:
    stems = []
    for path in sorted(LIB_DRAWABLE.glob("*.xml")):
        if STEM_RE.match(path.stem):
            stems.append(path.stem)
    return stems


def write_type_file() -> None:
    lines = [
        "package com.pelagornis.refineui.icons",
        "",
        "import androidx.annotation.DrawableRes",
        "",
        "/**",
        " * RefineUI System Icons.",
        " *",
        " * Android counterpart of iOS `RefineUIIcons`. Prefer typed values such as",
        " * [Search] or [Search24Regular] over raw `R.drawable` IDs.",
        " *",
        " * Generated by `scripts/generate_android_icons.py`. Do not edit by hand.",
        " */",
        "class RefineUIIcons internal constructor(",
        "    @DrawableRes val resId: Int,",
        "    val resourceName: String,",
        ") {",
        "    override fun equals(other: Any?): Boolean =",
        "        other is RefineUIIcons && resId == other.resId",
        "",
        "    override fun hashCode(): Int = resId",
        "",
        "    override fun toString(): String = \"RefineUIIcons($resourceName)\"",
        "",
        "    /** Filled counterpart for tab / selected chrome; falls back to `this`. */",
        "    val filled: RefineUIIcons",
        "        get() = when (resourceName) {",
    ]
    for stem in FILLED_COUNTERPARTS:
        filled = stem.replace("_regular", "_filled")
        lines.append(f'            "{stem}" -> RefineUIIcons.{pascal_case(filled)}')
    lines.extend(
        [
            "            else -> this",
            "        }",
            "",
            "    companion object {",
            "        // Chrome aliases — 24 pt, matching iOS `RefineUIIcons.search` etc.",
        ]
    )
    for alias, stem in CHROME_ALIASES:
        ident = pascal_case(stem)
        lines.append(
            f"        @JvmStatic val {alias}: RefineUIIcons get() = {ident}"
        )
    lines.extend(["    }", "}", ""])
    (OUT_DIR / "RefineUIIcons.kt").write_text("\n".join(lines), encoding="utf-8")


def write_catalog_files(stems: list[str]) -> int:
    for stale in OUT_DIR.glob("RefineUIIconsCatalog*.kt"):
        stale.unlink()

    chunks = [stems[i : i + CATALOG_CHUNK] for i in range(0, len(stems), CATALOG_CHUNK)]
    for index, chunk in enumerate(chunks, start=1):
        lines = [
            "package com.pelagornis.refineui.icons",
            "",
            "/** Generated catalog chunk. Do not edit by hand. */",
        ]
        for stem in chunk:
            ident = pascal_case(stem)
            lines.append(
                f'val RefineUIIcons.Companion.{ident}: RefineUIIcons get() = RefineUIIcons(R.drawable.{stem}, "{stem}")'
            )
        lines.append("")
        (OUT_DIR / f"RefineUIIconsCatalog{index:02d}.kt").write_text(
            "\n".join(lines), encoding="utf-8"
        )
    return len(chunks)


def generate_android_icons() -> bool:
    if not LIB_DRAWABLE.exists():
        print(f"❌ Missing {LIB_DRAWABLE}")
        return False

    stems = load_stems()
    if not stems:
        print("❌ No Android library drawables found")
        return False

    stem_set = set(stems)
    missing_aliases = [alias for alias, stem in CHROME_ALIASES if stem not in stem_set]
    if missing_aliases:
        print("❌ Missing chrome alias drawables: " + ", ".join(missing_aliases))
        return False

    missing_filled = [
        stem.replace("_regular", "_filled")
        for stem in FILLED_COUNTERPARTS
        if stem not in stem_set or stem.replace("_regular", "_filled") not in stem_set
    ]
    if missing_filled:
        print("❌ Missing filled counterparts: " + ", ".join(missing_filled))
        return False

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_type_file()
    chunks = write_catalog_files(stems)
    print(
        f"✅ Android: RefineUIIcons ({len(stems)} icons, {len(CHROME_ALIASES)} aliases, {chunks} catalog files)"
    )
    return True


if __name__ == "__main__":
    sys.exit(0 if generate_android_icons() else 1)
