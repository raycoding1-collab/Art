"""writes README.md from the shot list and the sources, so that the two cannot drift apart"""
import film as m
C=m.SRC; S=__import__('json').load(open(m.P+'/src/sources.json'))['sounds']; t=lambda f:f'{f//24//60}:{f//24%60:02d}'; row=[]
for i,s in enumerate(m.SHOTS):
    c=C[s[1]]; link=c.get('page') or 'https://images.nasa.gov/details/'+c['nasa'].replace(' ','%20'); row.append(f"| {t(m.span(i)[0])} | [{c['about']}]({link}) | {c['by']}"+(f" ({c['nasa']}, from {c['start']//60}:{c['start']%60:02d})" if 'nasa' in c else '')+' |')
n=m.CR//24
open(m.P+'/README.md','w').write(f"""# Variations, second version

A wide film of {n//60} minutes and {n%60} seconds (1920×960, 24 fps, with sound): [`variations-2.mp4`](variations-2.mp4). The [first version](../variations/) is unchanged.

The first version moved still photographs with software. This one is made only of **real moving footage**: {len(m.SHOTS)} shots from deep-sea dives, from the space station and from night skies over Chile. It starts in black water, rises through storms, city lights and auroras to the Milky Way, and comes back down. The same few forms keep returning: a coral and a coastline at night, an octopus arm and a storm, a sea star and the sun.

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
"""+'\n'.join(row)+"""

Footage by ESO is used under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) ([ESO's terms](https://www.eso.org/public/outreach/copyright/)). Footage by NOAA Ocean Exploration is used under [its terms](https://oceanexplorer.noaa.gov/about/media-kit/), NASA's under [its guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).

**Sound**

| What | Credit |
|---|---|
"""+'\n'.join(f"| [{v['about']}]({v.get('page',v['url'])}) | {v['by']} |" for v in S.values())+"""

"History" by Johan B. Monell is from ESO's music archive, under Creative Commons Attribution 4.0. It is played whole and unchanged except for its loudness. The whale and wind recordings were made by the hydrophone of [Glacier Bay National Park](https://www.nps.gov/glba/learn/nature/soundclips.htm).

The lettering is EB Garamond (SIL Open Font License).
""")
