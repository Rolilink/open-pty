# San Miguelito street survey

[Research directory](../) · [Zone guides](../../zones/san-miguelito/) · [Zone epic #137](https://github.com/Rolilink/open-pty/issues/137)

`<zone>.csv` ranks every mapped building, street and block of a zone by what a person on foot notices first. Each row gives its owner and one state: modelled in a scene, open, or out of scope with a reason. `python3 -B scripts/miguelito_survey.py S1 --write` regenerates it from the [field tables](../field/). © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

`<zone>-leads.csv` lists search leads for every ranked row that is in scope, screened on 2 January 2027.

- `N` to `NW`: one Mapillary capture ID near (4 to 60 m) and one far (60 to 160 m) from each compass side, written `near/far`. The screen drops captures hidden behind another mapped outline.
- `stretches`: one capture every 60 m along a street, or up to three inside a block.
- `commons`: Wikimedia Commons page IDs within 250 m with an open licence hint.
- `unseen`: the screen found no capture since 2020.

These are leads from coverage tiles. Nobody has opened most of them, and they say nothing about the subject or its rights. Open a capture at `https://www.mapillary.com/app/?pKey=ID` and a file at `https://commons.wikimedia.org/?curid=ID`, then follow the [discovery rules](../../MAPILLARY.md#automatic-discovery). The photos that informed a model are in that model's `.sources.json`, and its notes list the reviewed coverage by side. © Mapillary.
