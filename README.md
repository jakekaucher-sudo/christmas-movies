# christmas-movies

Christmas setup for the living-room Fire TV (Insignia 75", dumbtv home launcher).

- `movies.txt`: every Christmas movie streaming on the TV's services this week,
  `Title | services | poster URL` (posters from Wikipedia via `tools/posters.py`).
  Rewritten weekly by a scheduled task following [UPDATE.md](UPDATE.md); the TV fetches it
  once a week.
- `tv/christmas-magic.zip`: the one-command installer (Christmas home app with tile lights,
  Surprise Christmas movie button, Christmas movies A–Z screen, and the looping cat video).
  On the Mac: `cd ~/Downloads && unzip -oq christmas-magic.zip && bash christmas-magic/christmas.sh`
- `tv/dumbtv-christmas.patch`: the source changes on top of
  [humblemuzzu/dumbtv](https://github.com/humblemuzzu/dumbtv) @ 8209751, to rebuild the app
  (`git apply`, then `./launcher/build.sh`).

The TV reads `https://raw.githubusercontent.com/jakekaucher-sudo/christmas-movies/main/movies.txt`,
which only works while this repository is public.
