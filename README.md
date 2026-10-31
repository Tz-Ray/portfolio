# Portfolio

The source for my personal portfolio site: **https://tz-ray.github.io/portfolio/**

It shows the projects I've built, starting with the ones you can open and try:

- **Connection Recommender**: finds the right person to contact in your own LinkedIn network ([live app](https://connectionrecommender.web.app))
- **KeyPath**: a puzzle cipher built on keyboard input methods ([live site](https://tz-ray.github.io/keypath/))
- **Fluid Simulator Speedup**: performance work and a browser app for a 3-D fluid simulator ([live demo](https://tz-ray.github.io/vm3d-demo/))

## How it's built

Plain HTML and CSS. There's no build step, no JavaScript, and nothing loaded from other sites.
Light and dark mode follow your system setting.

| File | What it is |
|---|---|
| `index.html` | All of the page content |
| `styles.css` | Layout and colors |
| `assets/img/` | Project screenshots (1280×800 JPEG) |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are |

## Run it locally

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Deploying

GitHub Pages serves the site from the root of the `main` branch, so pushing to `main` updates it.
