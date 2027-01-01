# Open PTY neighborhood atlas

[Download the offline atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Research tables](../field/) · [Snapshot hashes](../snapshot.json)

Save the HTML file and open it in a recent browser. It reads bundled data on demand. A connection is needed only to follow an external reference. Switch between Spanish and English in the toolbar. Field observations retain the language they were reviewed in.

Try these searches.

- `Villa Zaíta` compares census rows on either side of a boundary.
- `w581765112` leads to the Pan de Azúcar Metro station and its credited photo references.
- `b2-2688` shows the distinction between a locality name match and a mapped administrative boundary.
- `B16d3c0f5d4dd` shows 15 possible roofs. Select **Show potential roofs** and zoom in. Compare them with open, dated evidence before drawing any footprint.
- `Bfc145020f368` flags a long strip for a perimeter check. Follow both road edges and check for a traffic island, median or path.
- `B68d595f13d07` opens another proposed block. `X02033` opens a crossing check.

Zoom in to inspect a location. The layer selector separates recorded height, number of floors, inference and missing information. A blank elevation beyond the scene grid remains unknown. Export a map for a review or use the [source-separated data kit](../field/README.md) to query individual features.

## Work on the interface

The public HTML includes maps and compressed data, plus Source Sans 3 under the SIL OFL. The source of the interface lives here. Run this command from the project root after placing the original download in `.cache/`.

```sh
python3 research/atlas/build.py .cache/open-pty-research-atlas.html .cache/my-atlas.html
```

The builder uses only Python's standard library. It verifies the original file against the [edition manifest](../snapshot.json), extracts the data, then assembles a new HTML file with the local CSS and scripts. Run it before changing anything to check that the output matches the downloaded file byte for byte. To try a UI change, edit the sources and build again with a fresh output name. Keep generated files out of Git.

For map changes, use the [contribution process](../../CONTRIBUTING.md). Record the issue, object IDs, source versions, terms and remaining uncertainty. Changing a rendered view never updates the source database.

## Reuse

[Project licenses](../../LICENSING.md) · [Dataset credits](../field/SOURCES.md) · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The atlas links to the credited photo pages. Browser history, access credentials and camera originals are excluded.
