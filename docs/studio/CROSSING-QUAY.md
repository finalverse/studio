# The crossing quay

An editable quay, boat, waiting room and luggage, compiled from a small drawing.

```sh
blender --background --python finalverse/invention/crossing_quay.py -- drawing.json quay.blend
python -m unittest finalverse.invention.test_crossing_quay
```

The drawing holds sizes and counts from closed lists. It has no field for a name, a letter or anything else about a resident, and an unknown field is refused. `test_crossing_quay.py` contains a complete example.

Before anything is drawn, `inspect` refuses a part that rests on nothing, a part that runs into another one, a boat with more than four units aboard (a bench takes two, a pot takes one) and anything standing in the 900 mm lane between the waiting room and the gangway.

The result is a `.blend` with one collection for each group, metric units, live bevels and a hull made of plain stations, and a `.json` with every part in millimetres. It is marked *review only*. It changes no world and grants nothing.

Checked with Blender 5.3.1 in background mode. The drawing opens, saves and renders. The native scenes do not load it yet.
