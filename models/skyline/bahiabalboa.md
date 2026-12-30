# PH Bahía Balboa

[From the viaduct](https://rolilink.github.io/open-pty/map/#C1-bahia-elevado) · [From above](https://rolilink.github.io/open-pty/map/#C1-bahiabalboa) · [From the bay](https://rolilink.github.io/open-pty/map/#street-centro-bahiabalboa) · [Entrance](https://rolilink.github.io/open-pty/map/#street-centro-bahiabalboa-detail) · [Contributors and photos](https://rolilink.github.io/open-pty/contributors/#scene/bahiabalboa)

The pale end wall comes into view as the elevated road turns past Megapolis. The [OSM way](https://www.openstreetmap.org/way/918964589/history/3) contains the name and full site outline. It has no height or floor count. The footprint is in both the Balboa and Paitilla surveys. It appears once in the model.

## How to check the shape

Start with the [12 Mapillary views](bahiabalboa.sources.json) by edward, registered on Wikimedia Commons under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Move along the sequence from the oblique first view toward the tall pale end. The closest frames separate the podium screen, deck fence and end returns. The temporary sign on the service wall is omitted. No photograph is used as a texture.

Look at the right edge of the tower to count the intervals visible beside the sign. About 26 repeating gallery intervals are visible above a lower volume. The [plan](bahiabalboa.plan.json) estimates two lower levels, 26 upper tiers and a stepped rooftop screen. **28 tiers and 98.8 m are modeling estimates.** The placement of the upper volume, far elevations, depth of the galleries, doors, finishes and roof equipment remain uncertain. Keep this outside the confirmed floor count.

The comparison view starts at 1.69 m above a sample on the modeled 16.9 m viaduct, close to the road photograph. The ground-level view uses the lower road. The two views show why the narrow returns can be easy to miss in a skyline-only review.

## Files and tests

Open the editable [Blender file](bahiabalboa.blend) or [glTF binary](bahiabalboa.glb). The [generator](bahiabalboa.py) uses the same seven collections as the other Balboa towers. Run `node --test scripts/bahia_balboa.test.js` to check the complete mesh and the two distant representations. The tests probe the roof steps, the gap behind the gallery lip and the clearance to the mapped parcel.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Source and terrain credits](../../SOURCES.md#ph-bahia-balboa).
