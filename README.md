# Portfolio

The source for my personal portfolio site: **https://tz-ray.github.io/portfolio/**

It opens on a table with thirteen objects, one for each project. Pick an object to read about that project.

| Project | What it is | Open it |
|---|---|---|
| Connection Recommender | Finds the right person to contact in your own LinkedIn network | [app](https://connectionrecommender.web.app) |
| Crimson Calendar | Calendar and to-do app from a 24-hour hackathon | [Devpost](https://devpost.com/software/taskcalendarapp) |
| Fluid Simulator Speedup | A 3-D fluid simulator, made 3 to 5 times faster | [demo](https://tz-ray.github.io/vm3d-demo/) |
| upset | Flip a bit in a Mars lander's memory and see if it still lands | [demo](https://tz-ray.github.io/upset/) |
| escapement | The small operating system the lander runs on | [demo](https://tz-ray.github.io/escapement/) |
| greenhorn | An 18-byte neural network that learns to land | [demo](https://tz-ray.github.io/greenhorn/) |
| switchback | Lays out mountain roads and keeps the digging cheap | [demo](https://tz-ray.github.io/switchback/) |
| loadpath | Finds the steel frame in a building file and checks what it can | [demo](https://tz-ray.github.io/loadpath/) |
| freshet | A flood model on computers that are allowed to fail | [demo](https://tz-ray.github.io/freshet/) |
| darkhorse | Chinese dark chess that tells luck from mistakes | [demo](https://tz-ray.github.io/darkhorse/) |
| KeyPath | A puzzle cipher made of keystrokes in other languages | [demo](https://tz-ray.github.io/keypath/) |
| hindsight | A debugger you query with SQL | [demo](https://tz-ray.github.io/hindsight/) |
| heirloom | A compiler for a small part of C that compiles itself and hides a secret | [demo](https://tz-ray.github.io/heirloom/) |

## How it's built

Plain HTML and CSS. The site has no build step, no JavaScript, and loads nothing from other sites. Light
and dark mode follow your system setting.

Where a project draws something worth looking at, the page shows that: switchback's map, loadpath's model of a
clinic and hindsight's timeline. The other pictures are 3-D scenes made with
[Blender](https://www.blender.org/). Every object in them is modeled in a Python script. The two pictures
for the Fluid Simulator are an illustration: `scenes/wake.c` is a small simulation written for them, and
`scenes/wake.py` draws it. They are not output of the research program. The graphs show numbers measured in the projects and are part of the HTML.

| File | What it is |
|---|---|
| `index.html` | All of the page content |
| `styles.css` | Layout and colors |
| `assets/img/` | The pictures |
| `assets/fonts/` | Archivo, under the SIL Open Font License |
| `scenes/` | The scripts that make the pictures, most of them for Blender |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are |

## Run it locally

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Render a picture

With Blender 5.2:

```
blender -b --python scenes/render.py -- escapement "$PWD/escapement.png" 1500 1000 28
```

The numbers are width, height and samples per pixel. `table` and `table_tall` are the opening picture, wide and
upright. They also write down where each object is, for the links on it. The commands for the fluid
pictures are at the top of `scenes/wake.c` and `scenes/wake.py`.

Some scenes use fonts that come with Windows. Set `FONTS` in `scenes/studio.py` to where yours are.

## Credits

- The clinic in loadpath's picture is a [test file by buildingSMART](https://github.com/Tz-Ray/loadpath#licence-and-sources),
  used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and colored by loadpath.
- The heights in switchback's map are from the U.S. Geological Survey (3DEP).
- The typeface is Archivo, under the SIL Open Font License.

## Deploying

GitHub Pages serves the site from the root of the `main` branch, so pushing to `main` updates it.
