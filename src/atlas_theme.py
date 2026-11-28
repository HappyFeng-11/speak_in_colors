"""Selection colors shared by Atlas maps, legends and statistical graphics."""
from typing import NamedTuple


class SelectionColors(NamedTuple):
    fill: str
    outline: str


SELECTION = {
    "People": SelectionColors("#F2B84B", "#85500C"),
    "Environment": SelectionColors("#EF8D99", "#9A3650"),
    "Opportunity": SelectionColors("#639DE5", "#28568D"),
}
