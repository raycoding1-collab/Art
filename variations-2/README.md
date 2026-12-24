# Variations, second version

A wide film of 3 minutes and 32 seconds (1920×960, 24 fps, with sound): [`variations-2.mp4`](variations-2.mp4). The [first version](../variations/) is unchanged.

The first version moved still photographs with software. This one is made only of **real moving footage**: 27 shots from deep-sea dives, from the space station and from night skies over Chile. It starts in black water, rises through storms, city lights and auroras to the Milky Way, and comes back down. The same few forms keep returning: a coral and a coastline at night, an octopus arm and a storm, a sea star and the sun.

- **Nothing was generated.** No picture, movement or natural sound was made with an image, video or sound generator.
- **The joins are plain cuts.** There are no zooms, wipes or effects between shots. Every camera movement is the real camera moving. The likeness is in the pictures.
- **The cuts follow the music**, which swells once every 4.36 seconds. Shots last one, one and a half, two or three swells.
- **Nothing is enlarged.** Every picture is shown at the size it was filmed or smaller.

The words are from Ralph Waldo Emerson's essay "History" (1841). The third sentence is shortened: the original reads "Nature is full of a sublime family likeness throughout her works; and delights in startling us with resemblances in the most unexpected quarters."

## What was changed

- Clips are shortened, cropped to 2:1 and colour-graded to one look, with light film grain. The electric blue of the diving lights is moved towards the colour of deep water, and black, contrast and brightness are adjusted.
- The deep-sea footage runs at 80 % of real speed. The footage from orbit is much faster than real life, as NASA published it, and runs here at between 0.8 and 1.3 times that speed. Repeated pictures in NASA's clips are left out, so that the movement is even. The cloud sea, the sunset and the night skies are time-lapse films.
- The space-station pictures are turned half round so that the Earth lies below. No picture is mirrored.
- In one jellyfish shot, the last few lines of a caption in the source are covered with the plain water below them.
- The whale recordings are cleaned of hiss and placed in a large artificial echo. They come from Alaska, not from the dives in the pictures.

## Rebuild it

Needs Python 3 with `numpy scipy opencv-python pillow`, `ffmpeg`, and about 12 GB of disk space.

```
./build.sh
```

`src/film.py` is the edit and the look, `mix.py` the sound, `render.py` and `finish.py` make the film, `check.py` tests it for flashes, stuck pictures and wrong lengths, and `fetch.py` downloads the sources. The repository holds a smaller copy of the film; the build also makes the full-quality one.

## Credits

NOAA, NASA, the National Park Service and ESO do not endorse this film.

**Film**

| At | What | Credit |
|---|---|---|
| 0:00 | [Comb jelly, Uchupi Canyon, 1,050 m, 2021](https://oceanexplorer.noaa.gov/multimedia/video-playlist-ex2103-ctenophore/) | NOAA Ocean Exploration, 2021 ROV Shakedown |
| 0:13 | [Spiral coral (Iridogorgia), slope of Rarotonga, 3,372 m, 2026](https://oceanexplorer.noaa.gov/multimedia/iridigorgia-coral/) | NOAA Ocean Exploration, 2026 Cook Islands ROV Exploration |
| 0:22 | [Siphonophore, Musicians Seamounts, about 800 m, 2017](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1708-siphonophore/) | NOAA Ocean Exploration, Deep-Sea Symphony: Exploring the Musicians Seamounts |
| 0:31 | [Jellyfish (Poralia), Gulf of Mexico, 1,054 m, 2018](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1803-jelly/) | NOAA Ocean Exploration, Gulf of Mexico 2018 |
| 0:40 | [Relicanthus daphneae, Ka‘ena Slope, 2025](https://oceanexplorer.noaa.gov/multimedia/anemone-6/) | NOAA Ocean Exploration, 2025 Beyond the Blue |
| 0:48 | [Ocean of clouds at the edge of the Atacama desert](https://www.eso.org/public/videos/farid_char_05/) | ESO/F. Char |
| 0:55 | [Octopus, Atlantic canyons and seamounts, 2014](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1404-octopus1/) | NOAA Ocean Exploration, Exploring Atlantic Canyons and Seamounts 2014 |
| 1:01 | [A storm from the space station](https://images.nasa.gov/details/jsc2022m000172_Earth_in_4K_Expedition_65_Edition) | NASA (jsc2022m000172_Earth_in_4K_Expedition_65_Edition, from 13:00) |
| 1:10 | [Coral with open polyps, submarine canyon dives, 2016](https://oceanexplorer.noaa.gov/multimedia/edu-themes-canyons-media-video-multimedia-bio-highlight/) | NOAA Ocean Exploration, 2016 Hohonu Moana |
| 1:14 | [City lights from the space station](https://images.nasa.gov/details/jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition) | NASA (jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition, from 36:30) |
| 1:23 | [Stalked glass sponge, East Muliāva Seamount, 3,825 m, 2026](https://oceanexplorer.noaa.gov/multimedia/large-deep-sea-glass-sponge/) | NOAA Ocean Exploration, 2026 American Samoa ROV + Mapping Exploration |
| 1:28 | [The Nile at night from the space station](https://images.nasa.gov/details/jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition) | NASA (jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition, from 48:20) |
| 1:36 | [Brisingid sea star among nodules, abyssal plain, Cook Islands, 5,600 m, 2026](https://oceanexplorer.noaa.gov/multimedia/sea-star-9/) | NOAA Ocean Exploration, 2026 Cook Islands ROV Exploration |
| 1:45 | [Cloud cells from the space station](https://images.nasa.gov/details/jsc2022m000172_Earth_in_4K_Expedition_65_Edition) | NASA (jsc2022m000172_Earth_in_4K_Expedition_65_Edition, from 36:12) |
| 1:54 | [Rippled sea floor south-west of Palmerston Island, 965 m, 2026](https://oceanexplorer.noaa.gov/multimedia/anemones-and-shrimp/) | NOAA Ocean Exploration, 2026 Cook Islands ROV Exploration |
| 1:58 | [Aurora from the space station](https://images.nasa.gov/details/jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition) | NASA (jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition, from 8:41) |
| 2:07 | [Whiplash squid, Kinlan Canyon, 1,030 m, 2019](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1905-whiplash-squid/) | NOAA Ocean Exploration, Deep Connections 2019 |
| 2:11 | [Trachymedusa, Mona Canyon, 3,900 m, 2015](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1502-jelly1/) | NOAA Ocean Exploration, Océano Profundo 2015: Exploring Puerto Rico’s Seamounts, Trenches, and Troughs |
| 2:16 | [Aurora over a storm, from the space station](https://images.nasa.gov/details/jsc2022m000172_Earth_in_4K_Expedition_65_Edition) | NASA (jsc2022m000172_Earth_in_4K_Expedition_65_Edition, from 32:00) |
| 2:22 | [Relicanthus daphneae, Ka‘ena Slope, 2025](https://oceanexplorer.noaa.gov/multimedia/anemone-6/) | NOAA Ocean Exploration, 2025 Beyond the Blue |
| 2:29 | [Sunset from La Silla](https://www.eso.org/public/videos/LaSillaSunset-11-2022-LC/) | ESO/L. Calçada |
| 2:37 | [Red brisingid sea star, seamount in American Samoa, 2,470 m, 2026](https://oceanexplorer.noaa.gov/multimedia/life-on-a-rock/) | NOAA Ocean Exploration, 2026 American Samoa ROV + Mapping Exploration |
| 2:42 | [Feather stars on coral, guyot near Wake Island, 2016](https://oceanexplorer.noaa.gov/multimedia/edu-themes-deep-sea-corals-media-video-multimedia-delilah/) | NOAA Ocean Exploration, Deepwater Wonders of Wake |
| 2:46 | [The Milky Way over Paranal](https://www.eso.org/public/videos/pao-atmw/) | ESO/B. Tafreshi (twanight.org) |
| 2:50 | [Lobate comb jelly, Gulf of Mexico, 770 m, 2018](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1803-ctneophore1/) | NOAA Ocean Exploration, Gulf of Mexico 2018 |
| 2:55 | [The Milky Way setting at Paranal](https://www.eso.org/public/videos/paranaltimelapse12n/) | ESO/C. Malin (christophmalin.com) |
| 3:08 | [Trachymedusa, Mona Canyon, 3,900 m, 2015](https://oceanexplorer.noaa.gov/multimedia/video-shorts-ex1502-jelly1/) | NOAA Ocean Exploration, Océano Profundo 2015: Exploring Puerto Rico’s Seamounts, Trenches, and Troughs |

Footage by ESO is used under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) ([ESO's terms](https://www.eso.org/public/outreach/copyright/)). Footage by NOAA Ocean Exploration is used under [its terms](https://oceanexplorer.noaa.gov/about/media-kit/), NASA's under [its guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).

**Sound**

| What | Credit |
|---|---|
| [Humpback whale contact calls](https://www.nps.gov/glba/learn/nature/upload/Humpback_whale_moo_etc_25Sep01-0840.mp3) | National Park Service, Glacier Bay / C. Gabriele |
| [Humpback whale “whup” call](https://www.nps.gov/glba/learn/nature/upload/Humpback_whale_whup_24Oct00-131753.mp3) | National Park Service, Glacier Bay / C. Gabriele |
| [Humpback mother and calf, June 2020](https://www.nps.gov/glba/learn/nature/upload/06_22_2020_1700-1725a_vocals_longer_MOMCALF_AMPLIFIED.mp3) | National Park Service, Glacier Bay / C. Gabriele |
| [Humpback whales in quiet water, June 2020](https://www.nps.gov/glba/learn/nature/upload/06_22_2020_1700-1725a_vocals_snip1-AMPLIFIED.mp3) | National Park Service, Glacier Bay / C. Gabriele |
| [Light wind on the sea, heard from below](https://www.nps.gov/nps-audiovideo/audiovideo/0f9867d8-fcf7-40d1-b846-3f7fb8100eb7.mp3) | National Park Service, Glacier Bay / C. Gabriele |
| [“History”](https://www.eso.org/public/products/music/monell-history/) | Johan B. Monell (www.johanmonell.com) |

"History" by Johan B. Monell is from ESO's music archive, under Creative Commons Attribution 4.0. It is played whole and unchanged except for its loudness. The whale and wind recordings were made by the hydrophone of [Glacier Bay National Park](https://www.nps.gov/glba/learn/nature/soundclips.htm).

The lettering is EB Garamond (SIL Open Font License).
