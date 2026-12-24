# Variations

A vertical film of 3 minutes and 7 seconds (1080×1920, 24 fps, with sound): [`variations.mp4`](variations.mp4). It follows [Circles](../circles/), which was about one shape. This one is about four: **branch, spiral, wave, cell**.

Lightning runs into a river, the river into a valley, the valley into a nerve, a tree, a plant. Each pattern opens the next picture along its own lines: trunk joins trunk, spirals unwind along their arms, waves arrive crest by crest, cells turn over one by one. At the end the same pictures share one telescope mirror.

The words are from Ralph Waldo Emerson's essay "History" (1841).

- **Every picture is a real photograph, telescope, spacecraft or microscope image, or real film.** Nothing was made with an image or video generator. Code did the cutting, alignment, camera moves, masks, lettering, grading and music.
- **The patterns are measured, not drawn.** Trunks are traced through the pictures, spiral arms are fitted by handedness, pitch and phase, waves by length and direction (for the clouds behind an island, the direction was judged by eye), and cells by their real outlines.
- **The music is a theme and variations too.** One short tune is a canon for the branches, walks through all twelve keys for the spirals, gives one note to each wave, and is tiled in threes, fours and fives for the cells. A sixteenth note is exactly four frames, so picture and sound share one grid.

## Rebuild it

Needs Python 3 with `numpy scipy opencv-python pillow numba`, and `ffmpeg`. Allow about 30 GB of disk space.

```
./build.sh
```

`src/film.py` is the edit, `lib.py` the picture engine, `branch.py`, `spiral.py`, `wave.py` and `labels.py` measure the four patterns, `score.py` is the music, and `check.py` tests the result for flashes and jumps. The repository holds a smaller copy of the film; the build makes the full-quality one.

## About the pictures

- Many colours are not what an eye would see. The nebulae, most of the galaxies, the Sun, the river deltas, the Mars ground and the stained cells use false or enhanced colour.
- The shock waves come from a technique that makes air visible (background-oriented schlieren). NASA's composite adds cut-out photographs of the two jets.
- The branch chapter joins nine separate photographs along one line. The mirror sequence is a collage: the pictures on the Webb telescope's mirror were never there.
- The brain cells are precursor cells and organoids grown in the laboratory. The heart cells are too.
- "A crystal" is one molecular step on a protein crystal, seen with an atomic force microscope.
- Pictures are cropped, turned, graded and masked, but never mirrored. A storm that turns the other way really does.
- The Emerson passage is shortened and its sentences are in a different order.

## Credits

NASA does not endorse this film. See [NASA's guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) for how its images may be used. The lettering is EB Garamond (SIL Open Font License).

**Film clips**

| What | Credit | NASA ID |
|---|---|---|
| Holiday Lights on the Sun | NASA/GSFC/SDO | GSFC_20141222_SDO_m11721_Lights |
| Arching Eruption | NASA/GSFC/SDO | GSFC_20150630_SDO_m11908_ArchingEruption |
| Flow Boiling and Condensation Experiment | NASA | fbce_sample1080p |

**Stills** (73)

| What | Credit | NASA ID |
|---|---|---|
| Screw dislocation on a crystal of the protein canavalin, atomic force microscope | NASA/MSFC | 0101744 |
| Supernova remnant filaments, Hubble Space Telescope | NASA/MSFC | 0301627 |
| Cracked mud, Merritt Island National Wildlife Refuge | NASA/KSC | 05pd1014 |
| Crystal of the protein canavalin | NASA/MSFC | 8901590 |
| Skylab: the spider Arabella and its first web in space | NASA/Skylab 3 crew | 9513727 |
| Starburst galaxy Messier 94 | NASA Goddard Space Flight Center | a-hubble-view-of-starburst-galaxy-messier-94_22411319925_o |
| AirBOS4: shock waves of a T-38 | NASA/JT Heineck | ACD21-0016-002_F4_P3_RGB_planedrop_cleaned |
| AirBOS4: shock waves of two T-38s | NASA/JT Heineck | ACD21-0016-003_F4_P4_4-15_12Hprint |
| James Webb Space Telescope Mirrors Will Piece Together Cosmic Puzzles | NASA/Goddard/Chris Gunn | GSFC_20171208_Archive_e000162 |
| Grand Swirls from NASA's Hubble | NASA Goddard Space Flight Center | GSFC_20171208_Archive_e001059 |
| spiral galaxy M83 | NASA, ESA, and the Hubble Heritage Team (STScI/AURA); W. Blair (STScI/Johns Hopkins University) and R. O'Connell (University of Virginia) | GSFC_20171208_Archive_e001262 |
| "Midget typhoon" in the western Pacific Ocean | NASA/GSFC/Jeff Schmaltz/MODIS Land Rapid Response Team | GSFC_20171208_Archive_e001411 |
| Phytoplankton bloom off South Africa | NASA/GSFC/Jeff Schmaltz/MODIS Land Rapid Response Team | GSFC_20171208_Archive_e001794 |
| Large-scale Fractal Motion of Clouds | NASA/GSFC/Landsat, Bob Cahalan | GSFC_20171208_Archive_e001880 |
| The Two-faced Whirlpool Galaxy | NASA, ESA, S. Beckwith (STScI), and the Hubble Heritage Team (STScI/AURA) | GSFC_20171208_Archive_e001925 |
| Van Gogh from Space | USGS/NASA/Landsat 7 | GSFC_20171208_Archive_e001928 |
| Meandering Mississippi | USGS/NASA/Landsat 7 | GSFC_20171208_Archive_e001929 |
| The Two-faced Whirlpool Galaxy | NASA, ESA, M. Regan and B. Whitmore (STScI), and R. Chandar (University of Toledo) | GSFC_20171208_Archive_e001935 |
| Matusevich Glacier | NASA Earth Observatory: Jesse Allen and Robert Simmon, EO-1 ALI data | GSFC_20171208_Archive_e001938 |
| Wide View of 'Mystic Mountain' | NASA, ESA, and M. Livio and the Hubble 20th Anniversary Team (STScI) | GSFC_20171208_Archive_e002064 |
| Coronal Rain, Solar Storm | NASA/GSFC/TRACE | GSFC_20171208_Archive_e002082 |
| Tropical Cyclone Gelane | NASA image by Jeff Schmaltz, MODIS Rapid Response Team, Goddard Space Flight Center | GSFC_20171208_Archive_e002145 |
| Open-cell and closed-cell clouds off Peru [detail] | NASA/GSFC/Jeff Schmaltz/MODIS Land Rapid Response Team | GSFC_20171208_Archive_e002150 |
| Lena Delta | NASA Goddard Space Flight Center | GSFC_20171208_Archive_e002160 |
| Open-cell and closed-cell clouds off Peru | NASA/GSFC/Jeff Schmaltz/MODIS Land Rapid Response Team | GSFC_20171208_Archive_e002165 |
| Extratropical Cyclones near Iceland | NASA | GSFC_20171208_Archive_e002167 |
| Al Khufrah Oasis, Libya | NASA/JSC | iss010e05266 |
| Seoul at night | NASA/JSC | iss010e12103 |
| Bouvet Island | NASA/JSC | iss017e016161 |
| Parana River floodplain, Argentina | NASA/Paolo Nespoli | iss027e011058 |
| Wave clouds near Ile aux Cochons | NASA/JSC | iss030e193144 |
| Phoenix, Arizona, at night | NASA/JSC | iss035e005438 |
| The Bahamas, from the space station | NASA/Scott Kelly | iss046e009103 |
| Zinnia flower in Columbus module | NASA/JSC | iss046e017204 |
| Eye of Hurricane Nigel, 2023 | NASA/JSC | iss069e090102 |
| The night lights of Baku, Azerbaijan | NASA/JSC | iss069e091732 |
| The night lights of the Nile | NASA/JSC | iss071e256968 |
| Neuron-like cells and their neurites | Istituto Italiano di Tecnologia | jsc2022e031232 |
| A preflight view 3D heart cells in suspension culture | Parvin Forghani, Ph.D., Emory University | jsc2022e072971 |
| Cross-section of a two-month-old cerebral organoid | Institut Pasteur-SupBiotech | jsc2024e006094 |
| Precursor cells for brain organoids (multiple sclerosis study) | New York Stem Cell Research Institute | jsc2024e021220 |
| Precursor cells for brain organoids (Parkinson's disease study) | New York Stem Cell Research Institute | jsc2024e021221 |
| Lightning Strikes at Pad 39B | NASA | KSC-20140329-PH-NAS01_0001 |
| Creative Photography - Sunrise; Spider Webs | NASA/Ben Smegelsky | KSC-20210315-PH-JBS01_0001 |
| Wildlife Photography - Bald Eagles | NASA/Ben Smegelsky | KSC-20260313-PH-JBS01_0107 |
| Wildlife Photography - Bald Eagles | NASA/Ben Smegelsky | KSC-20260313-PH-JBS01_0152 |
| Red-breasted merganser, Merritt Island | NASA/KSC | KSC-99pp0247 |
| Most Detailed Image of the Crab Nebula | NASA/ESA/JPL/Arizona State Univ. | PIA03606 |
| Closed Small Cell Clouds in the South Pacific | NASA/GSFC/LaRC/JPL, MISR Team | PIA03704 |
| Glacier-Like Flow on Arsia Mons Flank | NASA/JPL/Univ. of Arizona | PIA09648 |
| Astronomers Uncover One of the Youngest and Brightest Galaxies in the Early Universe | NASA/ESA/JPL-Caltech/STScI | PIA10237 |
| Pinwheel Looks Fab in Infrared | NASA/JPL-Caltech/STScI | PIA10967 |
| Hugli River Delta, India | NASA/GSFC/METI/ERSDAC/JAROS, and U.S./Japan ASTER Science Team | PIA11158 |
| Sand Dunes and Ripples in Proctor Crater, Mars | NASA/JPL-Caltech/University of Arizona | PIA11833 |
| Wide, Branching Channels | NASA/JPL-Caltech/Univ. of Arizona | PIA13151 |
| Polygonal Ridge in Gordii Dorsum Region, Mars | NASA/JPL-Caltech/University of Arizona | PIA13185 |
| Spider Web of Stars in IC 342A | NASA/JPL-Caltech | PIA14401 |
| A Twisted Star-Forming Web in the Galaxy IC 342 | NASA/JPL-Caltech | PIA14402 |
| Pinwheel Galaxy Rainbow | NASA/JPL-Caltech/ESA/STScI/CXC | PIA15630 |
| Crab Nebula, as Seen by Herschel and Hubble | ESA/Herschel/PACS/MESS Key Programme Supernova Remnant Team; NASA, ESA and Allison Loll/Jeff Hester Arizona State University | PIA17563 |
| Lake Sharpe, South Dakota | NASA/GSFC/METI/ERSDAC/JAROS, and U.S./Japan ASTER Science Team | PIA18204 |
| Prince Patrick Island, Canada | NASA/GSFC/METI/ERSDAC/JAROS, and U.S./Japan ASTER Science Team | PIA19222 |
| A Frost Enhanced Landscape | NASA/JPL-Caltech/Univ. of Arizona | PIA20289 |
| Staggering Structure | NASA/JPL-Caltech/Space Science Institute | PIA21627 |
| Close-up of Jupiter's Great Red Spot | Jason Major, from images by NASA/JPL-Caltech/SwRI/MSSS | PIA21772 |
| Chaotic Clouds of Jupiter | NASA/JPL-Caltech/SwRI/MSSS/Gerald Eichstad/Sean Doran | PIA22424 |
| The Enduring Charm of Martian Spiders | NASA/JPL-Caltech/University of Arizona | PIA22896 |
| Frosty Sand Dunes of Mars | NASA/JPL-Caltech/University of Arizona | PIA24420 |
| Fog Bank, Namib Desert, Namibia, Africa | NASA/JSC | s44-79-046 |
| Mississippi River Delta, Louisiana as seen from STS-62 | NASA/JSC | STS062-85-021 |
| Ganges River Delta, Bangladesh, India | NASA/JSC | sts066-92-013 |
| Earth observations of city lights in the Alps taken during STS-97 | NASA/JSC | sts097-355-011 |
| Earth observation image of Lake Powell taken during STS-100. | NASA/JSC | STS100-716-176 |
