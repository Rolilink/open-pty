# Archivo Nacional de Panamá · Calidonia

The long elevation on Avenida Perú faces southeast, between Calle 31
Este and Calle 32 Este. The original model keeps the two projecting ends
and the central portico of [w384909789 v4](https://www.openstreetmap.org/way/384909789/history/4).
The gate in [the street fence](https://www.openstreetmap.org/way/1568313841/history/1)
and the front stairs have slightly offset centers. The private service
opening at the other end stays clear. The main entrance is tagged
`wheelchair=no`. This is a streetscape model, without routing data.

## Evidence and estimates

The mapped building is neoclassical with **two levels**. There is no
height tag. The model estimates a 13.29 m roof and **16.42 m** to the
raised attic. Room heights, stairs, grille spacing, rear and roof details,
column flutes, palm positions and colors are approximate. Only the
eastern street tree has an individual map point. The seven courtyard
palms illustrate the planting seen in the dated photographs.

I used [Pierre Garrido’s 2016 view](https://commons.wikimedia.org/w/index.php?title=File:Vista_del_edificio_de_los_Archivos_Nacionales_de_Panam%C3%A1.jpg&oldid=1249001830)
for the four-column portico, upper vents, inscription and symmetry, and
Randy Navarro B.’s [oblique view](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_02.jpg&oldid=815749818)
and [wide view](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_01.jpg&oldid=815749824)
from 2017 for the capitals, side pavilion and palms. The three photographs
are CC BY-SA 4.0 on Wikimedia Commons. The model contains original mesh
work, including the letter strokes. No photographs or textures are embedded.
See [the register](archivo.sources.json) for individual terms, versions
and file hashes. Plan © OpenStreetMap contributors, ODbL 1.0.

The gate aligns with a painted crossing visible in Pierre Garrido’s
[29 September 2016 photograph](https://commons.wikimedia.org/w/index.php?title=File:Vista_del_edificio_de_los_Archivos_Nacionales_de_Panam%C3%A1.jpg&oldid=1249001830)
on Wikimedia Commons, CC BY-SA 4.0. The stripes on Avenida Perú are an
estimate based on that historical view. Their current condition is unknown.

## Rebuild and inspect

Run `.venv-blender/bin/python -B models/skyline/archivo.py` with bpy 5.3.1.
The editable scene uses meters and seven collections. Reopen the GLB at
`[-1974.174953, 15.0, 134.446108]` in Three.js or Godot with +Y up and
−Z north. The origin is the mapped centroid. Ground is an estimated
level in EGM2008, fitted to the project terrain. The fence and planting
extend outside the building outline. Objects with a `Near ` or `Mid `
prefix are dropped at successively longer viewing distances.

Inspect `#C1-archivo` and `#street-archivo`. The first view shows both
wings and the second approaches the entrance on Avenida Perú.
