from uuid import uuid4

from app.features.edge.models import PageJSONB


def test_page_jsonb_reads_snapshots_without_site_root_node_fields() -> None:
    page_id = uuid4()
    site_id = uuid4()
    site_node_id = uuid4()
    template_id = uuid4()
    snapshot = {
        "context": {
            "id": str(page_id),
            "name": "home",
            "display_name": "Home",
            "description": None,
            "template": {
                "id": str(template_id),
                "name": "page",
                "display_name": "Page",
                "path": "/templates/page",
            },
            "layout_name": "default",
            "site": {
                "id": str(site_id),
                "node_id": str(site_node_id),
                "name": "site",
                "display_name": "Site",
                "description": None,
                "default_locale": {
                    "name": "English",
                    "code": "en",
                    "language": {
                        "code": "en",
                        "name": "English",
                        "native_name": "English",
                    },
                },
            },
        },
        "route": {"path": "/home"},
        "placeholders": [],
    }

    page = PageJSONB().process_result_value(snapshot, None)

    assert page is not None
    assert page.context.site.root_node_id is None
    assert page.context.site.root_node_name is None
    assert page.context.site.root_node_display_name is None
    assert page.context.site.root_node_path is None
