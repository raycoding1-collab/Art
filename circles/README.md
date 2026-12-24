# Circles

A 32-second vertical film (1080×1920, 24 fps, with sound) that loops without a seam: [`circles.mp4`](circles.mp4).

One circle stays fixed in the frame while the world changes around it. The words are from Ralph Waldo Emerson's essay "Circles" (1841).

- **Every picture is a real photograph, telescope or spacecraft image, or real film.** Nothing was made with an image or video generator. Code did the cutting, camera moves, lettering, grading and music.
- 120 beats per minute at 24 fps makes one beat exactly 12 frames, so cuts can land on the beat.
- The last frame runs into the first, and the last chord resolves into the first.

## Rebuild it

Needs Python 3 with `numpy scipy opencv-python pillow`, and `ffmpeg`.

```
cd src
python3 fetch.py   # download the originals from NASA
./build.sh         # score, 768 frames in four parallel parts, encode
```

`film.py` is the edit, `engine.py` the picture engine, `score.py` the music, and `reg.json` the measured circle in each picture.

## About the pictures

- The retina is a mouse's, not a person's.
- Nebula, galaxy, supernova and Sun images use false colour: they show light the eye cannot see.
- The Blue Marble, night-side Earth, Jupiter's pole and the Hubble view of the Helix are composites of real observations.
- Pictures are cropped, graded and masked. The nested rings in the second half are a collage, not real places.
- One Emerson passage is shortened, and "Around" is capitalised where the film starts a new sentence.

## Credits

NASA does not endorse this film. NASA images are generally free to use, with two things to know before commercial use: some frames show recognisable astronauts, and the PROBA-2 picture belongs to ESA. See [NASA's guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).

**Film clips and sound**

| What | Credit | NASA ID |
|---|---|---|
| The Sun, SDO Year 6 time-lapse | NASA/GSFC/SDO: Scott Wiessinger, Tom Bridgman, Nicholeen Viall, Karen Fox | GSFC_20160212_SDO_m12144_Year6 |
| Perseverance's parachute opening over Mars | NASA/JPL-Caltech | JPL-20210222-M2020f-0001 |
| Saturn V launch, engine roar under three hits | NASA/MSFC/James Bilbrey | Ultimate Saturn V Launch w Enhanced Sound |

**Stills**

| What | Credit | NASA ID |
|---|---|---|
| Spitzer Celebrates Fourth Anniversary with Celestial Fireworks | NASA/JPL-Caltech | PIA09962 |
| The Infrared Helix | NASA / JPL-Caltech /Harvard-Smithsonian CfA | PIA03294 |
| The Mark of a Dying Star | NASA/JPL-Caltech/ESA | PIA03678 |
| Iridescent Glory of Nearby Helix Nebula | NASA/STScI | PIA18164 |
| Looking Down a Barrel of Gas at a Doomed Star | NASA/JPL-Caltech/ESA, Hubble Heritage Team (STScI/AURA) | PIA14443 |
| A Stellar Ripple | NASA/JPL-Caltech | PIA03296 |
| Galaxy with a view | ESA/Hubble & NASA | hubble-peeks-at-a-spiral-galaxy_18961260104_o |
| Southern Storms | NASA/JPL-Caltech/SwRI/MSSS | PIA21641 |
| Earth (Blue Marble composite) | NASA | PIA18033 |
| Black Marble - City Lights 2012 | NASA Earth Observatory | GSFC_20171208_Archive_e001593 |
| NASA's Hubble Sees A New Supernova Remnant Light Up | NASA, ESA, P. Challis (Harvard-Smithsonian CfA) | GSFC_20171208_Archive_e001896 |
| 2017 Total Solar Eclipse | NASA/Carla Thomas | AFRC2017-0233-005 |
| ESA's PROBA-2 View of Europe's Solar Eclipse | ESA/PROBA-2 | GSFC_20171208_Archive_e000754 |
| Full Moon at Kennedy Space Center | NASA/Kim Shiflett | KSC-20170809-PH_KLS02_0009 |
| 20-blade fan of the 12-Foot Pressure Wind Tunnel, 1995 | NASA Ames/Dominic Hart | ARC-1995-AC95-0203-50 |
| Vertical/Short Takeoff and Landing Model in the 10- by 10-Foot Supersonic Wind Tunnel | NASA Glenn | GRC-1979-C-01825 |
| Being "Secondary" is Important for a Webb Telescope Mirror | NASA/Ball Aerospace/Tinsley | GSFC_20171208_Archive_e001823 |
| Reflection in a spacesuit visor | NASA/JSC | iss072e363878 |
| Astronaut Suni Williams' camera is reflected in her spacesuit helmet's visor | NASA/JSC | iss072e575164 |
| Parachute for Perseverance | NASA/JPL-Caltech | PIA23890 |
| Astronaut Nichole Ayers poses for a portrait inside the seven window cupola | NASA/JSC | iss072e978930 |
| Expedition 36 Soyuz | NASA/Victor Zelentsov | 201305250007HQ |
| Airlock hatch, Space Shuttle Discovery | NASA/KSC | KSC-04pd0091 |
| Fan in the Ames 40x80 Foot Wind Tunnel, 1969 | NACA/NASA Ames | ARC-1969-AAL-5993 |
| Eye of Hurricane Nigel from the space station, 2023 | NASA/JSC | iss069e090102 |
| Burning sphere, SoFIE-GEL fire experiment on the space station, 2023 | NASA/JSC | jsc2023e002281 |
| Sphere of water filled with food coloring in microgravity | NASA/JSC | iss072e069592 |
| Sphere of water with food coloring in microgravity, 2024 | NASA/JSC | iss072e069543 |
| Impact Crater | NASA/JPL/Malin Space Science Systems | PIA03091 |
| Earth limb at sunrise | NASA/JSC | s09-11-675 |
| Sunrise, Earth Limb | NASA/JSC | STS052-23-022 |
| Blood vessels of a **mouse** retina, fluorescein angiogram | NASA/JSC | jsc2023e054752 |
| ISS-30 Star trail composite | NASA/Don Pettit | jsc2012e051505_alt |
| Spring Reveals Saturn Hexagon Jet Stream | NASA/JPL/Space Science Institute | PIA11682 |
| Curiosity First Sample Drilling | NASA/JPL-Caltech/MSSS | PIA16726 |
| Hole at Telegraph Peak Drilled by Mars Rover Curiosity | NASA/JPL-Caltech/MSSS | PIA19140 |
| Zinnia flower in Columbus module | NASA/Scott Kelly | iss046e017204 |
| Typhoon Chan-Hom "Eyes" NASA's Aqua Satellite | NASA/GSFC/Jeff Schmaltz/MODIS Land Rapid Response Team | GSFC_20171208_Archive_e000690 |
| A Breathtaking Earthset from Orion | NASA | art002e021278 |
| Altitude Wind Tunnel interior before demolition | NASA Glenn | GRC-2007-C-00386 |
| Altitude Wind Tunnel interior before demolition | NASA Glenn | GRC-2007-C-00387 |
| Altitude Wind Tunnel interior before demolition | NASA Glenn | GRC-2007-C-00381 |
| C3-class Solar Flare Erupts on Sept | NASA/SDO | GSFC_20171208_Archive_e001978 |
| Sun with a giant prominence, Skylab 3, 1973 | NASA/JSC | S74-23458 |

Lettering: EB Garamond, SIL Open Font License (`src/fonts/OFL.txt`).
