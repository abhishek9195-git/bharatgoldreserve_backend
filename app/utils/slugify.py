import re

def generate_slug(name: str) -> str:
    """
    Convert a name into a slug:
    - Lowercase
    - Replace spaces with hyphens
    - Remove non-alphanumeric characters except hyphens
    """
    slug = name.lower().strip()
    slug = slug.replace(" ", "-")
    slug = re.sub(r'[^a-z0-9-]', '', slug)
    return slug
