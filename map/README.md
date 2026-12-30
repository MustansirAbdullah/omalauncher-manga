# The city's map

The city is drawn from one file, `map.bin`, with every building and road of an area. Making it takes a few minutes, and a lot of memory for a big area, so do it on a computer.

1. Download the smallest extract with your area from [Geofabrik](https://download.geofabrik.de) (`.osm.pbf`) and save it as `map/dl/area.osm.pbf`.
2. Set the area in `area.py`: its middle and its edges. The values there cover the United Arab Emirates, with the Burj Khalifa in the middle.
3. Put the same middle in `LAT, LON` near the top of `bin/city`.
4. In this folder:

```sh
pip install numpy
python pack.py
python sea.py
```

`sea.py` is for areas with a coast: it works out which side of the shore is water.

5. Copy `map.bin` to `~/.local/share/city/map.bin` on the phone and run `luajit ~/.local/bin/city here again` in the launcher's terminal.

Try to keep to one country or less. The UAE comes to 52 MB. Many heights are guesses, because OpenStreetMap often doesn't have them.
