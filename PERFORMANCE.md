# Progressive loading in the city viewer

The browser requests the nearest tiles first. A distant result that arrives after a jump can be dropped before creating its meshes. A failed request stays visible for the current area. Leaving that area frees the tile for a retry on return. After an interrupted flight or the end of a drag, the viewer runs a final visibility check.

The renderer retains the far silhouette of each landmark. It can keep up to 24 inactive detailed models on desktop and 8 on a narrow screen. Active models stay visible. Eviction checks for shared resources before disposal. A 16-bit normalized buffer stores ordinary vertex colours and normals on larger city meshes. Positions, picking metadata, small meshes and extended-range colours keep their original representation.

## Repeat the test

Use the same computer, browser and quality settings on both branches. Build in an isolated checkout. Start a local preview from that checkout.

```sh
npm run build
npm run preview -- --port 4178 --strictPort
```

In another terminal at the root of the checkout, run one test at a time. Install the project dependencies and Chrome first. Change the labels for subsequent runs. The profiler refuses to overwrite a previous result.

```sh
node scripts/route_profile.mjs --label city-1 --device desktop
node scripts/route_profile.mjs --label narrow-1 --device phone
node scripts/route_profile.mjs --label ramp-1 --device desktop --hill
node scripts/route_profile.mjs --label ramp-narrow-1 --device phone --hill
node scripts/stream_smoke.mjs
```

Each profile writes an ignored JSON report under `.cache/`. Use the same copy of the profiler when testing a base commit. The final smoke test deliberately returns one local 503, leaves the failed area, comes back, then interrupts a camera flight. Run it on the revised viewer. For a longer tour add `--long` to a city replay. Keep the continuous hill run separate.

## Mac mini results on 1 January 2027

These runs compare the [Canal build](https://github.com/Rolilink/open-pty/commit/b047ae10fdf7fb422cdff4aa90fdeb45a4b56f0d) with the same geometry and the revised loader. See [#1594](https://github.com/Rolilink/open-pty/issues/1594). The machine was an Apple M4 running headless Chrome 159.0.8154.113 on macOS. Desktop used 1280 × 800. The 390 × 844 profile emulates a phone in the same browser. HTTP caching was off, with in-page caches retained for the return leg.

The 13 stops start in Casco, visit Samaria, pull back from the steps, turn around at Pan de Azúcar, visit Coco del Mar and Costa del Este, cross Centenario and return to Casco. The revised camera radius at the stair zoom changed from 80 to 117.6 m. An earlier pilot zoomed into a distance limit. That pilot, including one interrupted cold start, is excluded. All twelve runs in this table finished with zero failed assets or page errors.

Each column gives the median of three runs. Frame times are medians of per-stop statistics. Long frames count intervals of at least 50 ms. Heap values are sampled Chrome JavaScript memory in decimal MB. The buffer column is the peak difference in allocated attribute bytes relative to the float representation.

| View and build | Route ms | First usable ms | Frame ms | p95 ms | Worst ms | Long frames | Peak heap MB | Return heap MB | Buffer savings MB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Desktop before | 28231 | 2746.4 | 66.6 | 133.3 | 450 | 249 | 1727.7 | 932.6 | 0 |
| Desktop after | 28587 | 2661.8 | 66.65 | 133.3 | 383.4 | 251 | 1768 | 576.8 | 275.5 |
| Phone before | 28293 | 2683.2 | 66.65 | 133.2 | 450.1 | 246 | 2058 | 897.8 | 0 |
| Phone after | 27913 | 2476.1 | 66.5 | 116.7 | 450 | 242 | 1942.8 | 1154.2 | 275.5 |

The revised route used 275.5 MB less storage for the affected attributes at peak. Overall heap varied. Phone return heap increased, and desktop peak heap was slightly higher. Route time moved in opposite directions across the two layouts. This sample establishes a storage reduction. It does not establish faster frame rates, GPU memory savings or performance on a physical phone.

### Continuous climb

The separate drive follows Centenario from 18,480 m to 18,570 m along the route, then reverses. The target crosses a cell boundary near 18,520.33 m. Each layout completed 45 two-metre steps in each direction, each confirmed by the distance control and a render submission. The forward and return legs took 5.67 and 5.43 seconds on desktop, 5.75 and 5.34 seconds on the phone layout. Long frame intervals persisted. A submitted frame is a CPU-side observation. Confirm visible continuity on a real device before choosing smaller budgets.
