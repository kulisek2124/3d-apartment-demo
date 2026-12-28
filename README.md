# Interactive 3D apartment demo

A showroom page for a fictional residential building with 12 apartments. It runs in the browser, with no plugins and no build step.

![Living room rendered from the same 3D model](preview.jpg)

## What it does

- **Pick an apartment** on a 3D model of the building.
- **Overview:** open the apartment as a dollhouse and look at the layout from above.
- **Walk inside:** move through the rooms at eye level with mouse, touch or keyboard.
- **Realistic 360°:** ray-traced views of the living room, bedroom and study.
- **Configure:** switch material packages and day or evening light, and see the price change.
- English and Czech, desktop and mobile layout.

## Run it

```bash
python3 -m http.server 8080
```

Then open <http://localhost:8080>. An internet connection is needed for Three.js (jsDelivr) and the web font.

## How it is built

| File | Purpose |
|---|---|
| `index.html` | the whole app: building, apartments, furniture and controls in Three.js, all geometry made in code |
| `living.jpg`, `bedroom.jpg`, `study.jpg` | 360° panoramas rendered in Blender Cycles from the same model |
| `tools/render.py` | Blender script that sets up materials and light and renders the panoramas |
| `tools/cams.json` | camera positions for the renders |

`tools/render.py` expects the apartment exported from the page as `apt.glb`, which is not included here because of its size.

The building, prices and apartments are made up. The inquiry form does not send anything.
