from typing import Literal

from ocelescope import COMPUTED_SELECTION, Plugin, PluginInput, plugin_method

from .totem import Temporal_Relation_Constant, Totem


relation_map: dict[Literal["During", "Preceeds", "Parallel"], Temporal_Relation_Constant] = {
    "During": "D",
    "Preceeds": "P",
    "Parallel": "I",
}


class Input(PluginInput):
    filtered_relation: Literal["During", "Preceeds", "Parallel"]
    filtered_out_objects: list[str] = COMPUTED_SELECTION(provider="get_objects")

    @staticmethod
    def get_objects(totem: Totem):
        return totem.object_types


class TotemFilter(Plugin):
    label = "TOTeM Filter"
    description = "Filter out a temporal relation and selected object types"
    version = "0.1.0"

    @plugin_method(label="Filter out temporal relation")
    def example(
        self,
        totem: Totem,
        input: Input,
    ) -> Totem:
        excluded_tr: Temporal_Relation_Constant = relation_map[input.filtered_relation]
        filtered_out = set(input.filtered_out_objects)

        filtered_edges = [
            e.model_dump()
            for e in totem.edges
            if (
                # ⛔ EXCLUDE edges with this temporal relation (forward or inverse)
                e.tr != excluded_tr
                and e.tr_inverse != excluded_tr
                # ⛔ EXCLUDE edges touching filtered-out objects
                and e.source not in filtered_out
                and e.target not in filtered_out
            )
        ]

        remaining_objects = [ot for ot in totem.object_types if ot not in filtered_out]

        return Totem(
            object_types=remaining_objects,
            edges=filtered_edges,
        )
