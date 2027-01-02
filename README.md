# Open PTY

Explore Panama City in 3D, from the waterfront towers to the streets of Casco Antiguo. Help build it one neighborhood at a time.

[**Explore in 3D**](https://rolilink.github.io/open-pty/map/#sky-balboa) · [**Watch Panamá en movimiento · 1:56**](https://rolilink.github.io/open-pty/#film) · [**Contributor map**](https://rolilink.github.io/open-pty/contributors/) · [**Choose a neighborhood**](zones/)

[![Avenida Balboa skyline and the curve of the Cinta Costera seen from the bay in Open PTY](https://rolilink.github.io/open-pty/media/balboa-skyline.jpg)](https://rolilink.github.io/open-pty/map/#sky-balboa)

*Avenida Balboa from Panamá Bay. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). [Terrain and credits](TERRAIN.md#credits).*

## Made with Open PTY

[**Panamá en movimiento**](https://rolilink.github.io/open-pty/#film) follows a morning walk in Costa del Este, a ride along Avenida Balboa, a raspado in Plaza de Francia and a ship from Miraflores to Puente de las Américas. [Plaza short · 0:40](https://rolilink.github.io/open-pty/#plaza-film) · [Scenes and credits](zones/FILM.md)

[**Watch Puente de las Américas · 53 seconds**](https://rolilink.github.io/open-pty/#bridge-film)

<a href="https://rolilink.github.io/open-pty/#bridge-film"><img src="https://rolilink.github.io/open-pty/media/americas-bridge.jpg" width="520" alt="Watch Puente de las Américas. The bridge spans the Panama Canal in this Open PTY preview."></a>

[Gilberto Ramos (cpu-16)](https://github.com/cpu-16) turned his Open PTY bridge model into a short film. He added rust and rivets to the steel, traffic on the deck and ships passing beneath the arch.

[Explore the bridge in 3D](https://rolilink.github.io/open-pty/map/#Z2-arch) · [Blender model and notes](models/skyline/americas.md#files-and-placement) · [Original film and credits on GitHub](https://github.com/Rolilink/open-pty/pull/532#issuecomment-8272757715)

*Preview rendered in Open PTY with [Gilberto Ramos’s model](models/skyline/americas.md#terms) (CC BY 4.0). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). [Terrain credits](TERRAIN.md#credits).*

## What to model next

Start with the [Panama Canal and Amador](zones/canal-y-oeste/). In priority areas, follow every building down to its entrance, pavement and planting. Elsewhere, model landmarks and Metro entrances individually and vary ordinary buildings using local references.

[Modeling priorities and examples](STRATEGY.md) · [Estrategia en español](docs/estrategia.md)

## Pick a block to research

[Download the neighborhood atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) or [browse the 37 district plans](research/field/). Search for a barrio, a GitHub issue or an OpenStreetMap ID. Try `w581765112` to see the evidence for Pan de Azúcar station. The atlas distinguishes mapped features, estimates and gaps.

## Explore the six zones

[Find your barrio](research/) in one of six zone epics. Each zone folder has four starting views and tasks. Featured areas also have images and short tours of detailed models. On the [interactive map](https://rolilink.github.io/open-pty/), nearby blocks load first. Zoom in to see individual buildings. On a phone, drag with one finger and pinch with two.

| Zone | Places to start | Tour |
| --- | --- | --- |
| [Panamá Centro](zones/panama-centro/) | Avenida Balboa · Calle 50 and Paitilla · Betania and Corredor Norte · Panamá Viejo | [Play 12 s](https://rolilink.github.io/open-pty/#tour-panama-centro) |
| [Casco Antiguo](zones/casco-antiguo/) | Plaza Mayor · San Francisco de Asís · Las Bóvedas · Santa Ana and 5 de Mayo | [Play 6 s](https://rolilink.github.io/open-pty/#tour-casco-antiguo) |
| [Canal and west bank](zones/canal-y-oeste/) | Amador · Arraiján and Las Américas · Miraflores and Pedro Miguel · Gamboa and Centenario | Detail work open |
| [Panamá Este](zones/panama-este/) | Costa del Este · Don Bosco and Pedregal · Tocumen and 24 de Diciembre · Pacora and Cerro Azul | [Play 6 s](https://rolilink.github.io/open-pty/#tour-panama-este) |
| [San Miguelito](zones/san-miguelito/) | San Miguelito interchange · Samaria and Torrijos Carter · Los Andes · Villa Lucre and Brisas del Golf | Detail work open |
| [Panamá Norte](zones/panama-norte/) | Villa Zaita · Gonzalillo · Chilibre · Caimitillo | Detail work open |

## Contribute a block

**[Tu barrio en 3D con un agente · 2 min 13 s](https://github.com/user-attachments/assets/ba1eb15a-6f32-46e2-b7b1-063add13ae1f)** · [Pasos y mensajes para copiar](docs/guia-rapida.md) · [Guía completa en español](docs/primer-aporte.md)

1. [Pick a barrio issue](research/) and check what others are working on. Name the building, crossing or short stretch you want to cover.
2. Check an open source, review a model or build a small feature in Blender. You can also [give a local coding agent one bounded task](CONTRIBUTING.md#use-your-own-ai-budget). Keep your accounts and keys private.
3. Open a pull request with the issue number, sources, checks and any estimates. For 3D changes, add an aerial view and street views or a short tour.

Start with the [contributor guide](CONTRIBUTING.md). A first evidence check needs no Blender installation or API key.

## Run locally

Use Node.js 24 and a browser with WebGL 2. A single-branch clone skips the published site and video history.

```sh
git clone --single-branch --branch main https://github.com/Rolilink/open-pty.git
cd open-pty
npm ci
npm run dev -- --port 5178 --strictPort
```

Open [localhost:5178](http://127.0.0.1:5178/). See the [viewer and rebuild guide](GUIDE.md) for tests, terrain, exports and coverage, or try the [Godot example](examples/godot/).

## Sources and reuse

Open PTY uses [MIT](LICENSE) for general code, [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) for Blender API scripts and [CC BY 4.0](LICENSES/CC-BY-4.0.txt) for original models and documentation. Individual grants and source terms take precedence.

This is a work in progress. Some buildings have detailed models, others use mapped outlines. Many heights are estimates. See [coverage](NEIGHBORHOODS.md), the [source register](SOURCES.md) and [full notices](GUIDE.md#coverage-and-attribution).

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The derived database is available in this repository. [Terrain](TERRAIN.md) uses modified Copernicus data. [Canopy](NORTH.md) uses ESA WorldCover 2021. Three.js is MIT licensed. See [reuse by file type](LICENSING.md) for credits, existing CC0 grants and material on hold.
