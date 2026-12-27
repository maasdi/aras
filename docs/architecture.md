# How it works

```mermaid
flowchart LR
  A["model/ (Python)<br/>shapes, light, pictures"] --> B["public/assets/<br/>3D models and pictures"]
  B --> C["src/ (TypeScript)<br/>the website"]
  C --> D["npm run deploy"] --> E["gh-pages branch<br/>the live site"]
```

Working out realistic light takes far too long for a phone. So `model/` does it once, ahead of time,
and saves the light as pictures called **lightmaps**. The website only has to show them.

## The website: `src/`

| Folder             | Job                                                               |
| ------------------ | ----------------------------------------------------------------- |
| `main.ts`          | Starts everything in order                                        |
| `state.ts`         | The choices a visitor has made: design, time, lamps, furniture    |
| `saved-choices.ts` | Remembers those choices on the device for the next visit          |
| `config/`          | Facts to edit: rooms, designs, floor plan, daylight, quality      |
| `loading/`         | Downloads, the loading screen and pictures                        |
| `scene/`           | The home itself, the view outside, the movie, what is visible     |
| `rendering/`       | Drawing: materials, lightmaps, reflections, frame loop            |
| `navigation/`      | Moving: turning the overview, walking, finding a way around walls |
| `ui/`              | Buttons, panels, room cards, small map, tape measure              |
| `updates/`         | Keeps files for the next visit and always gets the newest version |
| `styles/`          | How the page looks                                                |

## The 3D home: `model/aras_model/`

| File or folder                | Job                                                      |
| ----------------------------- | -------------------------------------------------------- |
| `plan.py`                     | Walls, doors, windows and room areas from the floor plan |
| `shell.py`                    | Turns the plan into walls, floors and ceilings           |
| `materials.py`                | Every colour and surface                                 |
| `geometry/`                   | Basic shapes: boxes, tubes, cushions, curtains, plants   |
| `furniture/`                  | One file per room or kind of furniture                   |
| `home.py`                     | Which furniture belongs to which design, in order        |
| `pipeline/packing.py`         | Joins the pieces into a few large ones                   |
| `pipeline/lighting.py`        | Works out the light, by day and with lamps               |
| `pipeline/denoising.py`       | Removes the grain from the light                         |
| `pipeline/finishing.py`       | Repairs small flaws and writes the 3D file               |
| `pipeline/shared_bathroom.py` | The second bathroom, shared by both designs              |
| `pictures/`                   | Surfaces, the view outside and the loading drawing       |

Positions in `plan.py` are pixels on the floor plan. `plan_x` and `plan_y` turn them into metres.

Some things are placed at random, such as leaves and chair angles. The random numbers start the same
way each time, so the home always comes out the same. Adding something random in the middle changes
what comes after it.

## The files in `public/assets/`

Each design has `home.glb` (shapes), `scene.json` (surfaces and what blocks walking) and `lightmaps/`:

- `fixed`: walls, floors, ceilings and kitchen, with furniture in the home
- `loose`: the furniture
- `empty`: the same rooms with the furniture taken out

Every lightmap has a `day` and a `lamps` version. The website mixes the two with the time slider.

Materials in `home.glb` are named `material|room|tags`. The website uses the room to choose
reflections, and the tag to know what to hide when the furniture is taken out.

A tag such as `door-bed2` marks the parts of a door. Doors are modelled open. `scene.json` says how each
one turns or slides to close, and `src/scene/doors.ts` moves them. Their light is worked out half open
and without shadows, because a door that moves away must not leave its shadow on the wall.

Tags such as `fan-living` mark the blades of a ceiling fan, which `src/scene/fans.ts` turns. They cast no
shadows for the same reason.

`movie.webp` in the Walnut Café is a finished picture that the model tool does not make.

`phone/` holds smaller copies of large pictures. Phones download these instead, and the model tool makes
them after every build.

## Fast visits and new versions

After the home is on screen, `src/updates/` saves its files on the device and quietly fetches the
other design. The next visit then needs almost no download.

New versions still arrive straight away:

1. Every visit asks the server for the newest page. Only without internet is the saved page used.
2. The address of every file contains a code that changes with its content. An update therefore
   downloads only the files that changed, and removes the old ones.
3. A page that stays open checks now and then, and shows "New version ready. Tap to refresh".

There is nothing to remember when publishing: `npm run deploy` takes care of the codes.

## Where to change what

| I want to…                         | Go to                                                  |
| ---------------------------------- | ------------------------------------------------------ |
| Change a room's name, size or text | `src/config/rooms.ts`                                  |
| Rename a design                    | `src/config/designs.ts`                                |
| Change a colour or surface         | `materials.py`, then build the design                  |
| Add or move a ceiling fan          | `ceiling_fans.py`, then build the design               |
| Add or change a door               | `doors()` in `furniture/structure.py`, then build all  |
| Move or change furniture           | the room's file in `furniture/`, then build the design |
| Change the second bathroom         | `furniture/second_bathroom.py`, then build `bathroom`  |
| Add a design                       | `designs.py`, `home.py` and `src/config/designs.ts`    |
| Move a wall                        | `plan.py` and `src/config/plan.ts`, then build `all`   |

After moving a wall, run `python -m aras_model loading-plan` and paste the drawing into `index.html`.
A test tells you when the two no longer match.
