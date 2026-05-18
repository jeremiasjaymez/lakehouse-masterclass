from pyiceberg.catalog import load_catalog


def get_catalog():
    catalog = load_catalog(
        "rest",
        uri="http://localhost:8181",  # placeholder si luego usas REST catalog
    )
    return catalog
