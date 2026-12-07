# PrinterCAD

<img src="./log-256x256.png" alt="图片描述" width="100" style="float: left; margin-right: 15px; margin-bottom: 10px;" />

**CAD-grade precision, right inside Blender's Edit Mode.**

PrinterCAD isn't traditional CAD, yet it handles traditional CAD tasks effortlessly.

PrinterCAD adds the *"make this exactly 77.7 mm"* behavior you expect from CAD tools — while keeping everything Blender lets you do: no constraint sketcher, no parametric history tree, nothing to break, nothing to re-solve.

You keep modeling from vertices, edges and faces, the way it already makes sense to you. 

Beginners get guardrails; experienced users get efficiency.

Ideal for 3D-printed parts — brackets, enclosures, jigs, replacements — and for any mesh that has to *fit*.




## Demo and Usage

[Click to watch demo video](https://youtu.be/Mr3lSi9BSow).
---

## Install
1. Download this repository.
2. In Blender menu, `Edit ▸ Preferences ▸ Add-ons ▸ add-on settings ( top right corner of panel ) ▸ Install from disk...`
3. Choose main.py in this repository.
---

## Why it feels good to use

* **Numbers where you edit.** No separate sketch, no mode switch. The panel sits in the sidebar and shows the values of whatever you just selected.
* **Live, not deferred.** Change the value and the geometry moves immediately — you can drag a number and watch the part flex with it.
* **It doubles as a measuring tool.** Distances and angles of your selection are printed right in the panel, no extra add-on or measure mode needed.
* **Helper geometry that stays out of your way.** Construction points and circles are tracked in a list, so you can always find them, untrack them or delete them in one click.
* **No command line required.** No cryptic syntax, no hunting for shortcuts. Just pick your geometry and adjust the values directly in the UI.
---

## Features

### Vertices

| Do this | Select (click one by one, order matters) | How |
|---|---|---|
| See / Set an exact distance | 2 vertices | type a value in **2 Vertices' length** — the last vertex moves |
| See / Set an exact angle | 3 vertices (the second-to-last is the corner) | type a value in **3 Vertices' Angle** |
| Snap a vertex onto a plane | 4 vertices (the 4th one moves) | **Vertex to Plane** |
| Mate one plane to another | 6 vertices, 3 + 3 | **Plane to Plane** — add an offset to sit it *above* the target plane |

*Also shows the current length/angle of your selection, so you can measure without any tool.*

### Edges

| Do this | Select | How |
|---|---|---|
| See the length of every selected edge | edges | listed as *index → length* in the panel |
| Set an exact length | 1 or more edges | **Set Length**, with **Flip End** (which end moves) and **Both Ends** (grow symmetrically) |
| Read the angle between two edges | 2 edges | shown in **2 Edges' Angle** |
| Split edges into equal segments | 1 or more edges | set a count, then **Create Equidistant Points** |
| Stand edges upright on a surface | exactly 1 face + the edges to straighten (edges that aren't part of that face) | **Make Edges Perpendicular to Surface** |

### Faces

| Do this | Select | How |
|---|---|---|
| Make faces flat and coplanar | the faces to flatten | **Flatten Surfaces** — the base index picks which 3 corners of each face define its flat plane |
| Look straight at a face (then edit on it) | 1 face | **View Align to Face** |

### Construction geometry

| Do this | Select | How |
|---|---|---|
| Mark real geometry as helper | verts / edges | **Track Selection** / **Untrack Selection** |
| Get the center of a selection | verts, edges or faces | **Create Mass Center** — creates a tracked center point |
| Draw a circle around a point | 1 vertex | set a radius and a point count, then **Create Circle From Center Point** |
| Draw a circle through an arc | 3 or more vertices | **Create Circle From Arc Points** |
| Find, keep or remove helpers | — | the **Construction Elements** list: per-item *Untrack* / *Delete*, plus **Untrack All** and **Delete All** |

Every tool is also searchable: press <kbd>F3</kbd> and type its name (for example *Flatten Surfaces*).

---


## Good to know

* **Edit Mode only.** The tab tells you so when you're in Object Mode.
* **Apply transforms first.** Unapplied scale or rotation skews the math — the panel warns you and offers a one-click **Apply all transforms** button.
* **Units:** meters and millimeters. Use **Length Unit Scale Factor** when your model was drawn at a different scale.
* **Click elements individually** for the vertex tools — box/lasso select doesn't record the click order these tools rely on.
* **Construction elements are normal mesh geometry with a flag**, not hidden objects: they stay in the mesh until you untrack or delete them, so clean them up before exporting or slicing.

---

# LICENSE
GPL-3.0 or later




