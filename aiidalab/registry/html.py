"""Generate the app registry website HTML pages."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Generator
from pathlib import Path

from jinja2 import (
    ChoiceLoader,
    Environment,
    FileSystemLoader,
    PackageLoader,
    select_autoescape,
)

from ..utils import sort_semantic


def build_html(
    base_path: Path, apps_index: dict, apps_data: dict, templates_path: Path | None
) -> Generator[Path]:
    """Generate the app registry website at the base_path path."""

    # Create base_path directory if needed
    base_path.mkdir(parents=True, exist_ok=True)

    # Setup template environment
    loaders: list[FileSystemLoader | PackageLoader] = []
    if templates_path:
        loaders.append(FileSystemLoader(templates_path))
    loaders.append(PackageLoader(__name__))

    env = Environment(
        loader=ChoiceLoader(loaders),
        autoescape=select_autoescape(["html", "xml"]),
    )
    env.filters["sort_semantic"] = sort_semantic  # ty: ignore[invalid-assignment]

    app_page_template = env.get_template("app_page.html")
    main_index_template = env.get_template("index.html")

    # Make single-entry pages based on app_page.html
    base_path.joinpath("apps").mkdir()
    html_template_data: dict[str, dict] = defaultdict(dict)

    for app_id in apps_index["apps"]:
        subpage = base_path.joinpath("apps", app_id, "index.html")
        html_template_data[app_id]["subpage"] = str(subpage.relative_to(base_path))
        html_template_data[app_id]["metadata"] = apps_data[app_id]["metadata"]
        html_template_data[app_id]["releases"] = apps_data[app_id]["releases"]

        subpage.parent.mkdir()
        subpage.write_text(
            app_page_template.render(
                category_map=apps_index["categories"], **html_template_data[app_id]
            ),
            encoding="utf-8",
        )
        yield subpage

    # Make index page based on main_index.html
    rendered = main_index_template.render(apps=html_template_data)
    outfile = base_path / "index.html"
    outfile.write_text(rendered, encoding="utf-8")
    yield outfile
