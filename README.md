# :robot: myzhar.tech - [![CC BY-NC-SA 4.0][cc-by-nc-sa-image]][cc-by-nc-sa]

## Run locally

If you have **docker** and **docker-compose** you can use only this command

```bash
docker-compose up -ddocker-compose up -d
```

**Note:** If you are updating `config.yml` or `_config.dev.yml` please **restart** container.

## Install ruby and run on your host

If you want install all environment on your desktop you need to install **ruby**:

<https://gorails.com/setup/ubuntu/20.04#ruby-rbenv>

* Using rbenv
* version 2.7.3

When is done, please run:

```bash
bundle
```

to run on your local machine, please execute:

```bash
rake serve
```

eq of: `bundle exec jekyll serve --config _config.yml,_config.dev.yml --incremental --livereload`

## Synchronize MakerWorld print profiles

MakerWorld's web pages are protected by Cloudflare, so profile data is fetched
from its public Bambu Lab design-service API instead of scraping HTML. To
refresh every MakerWorld project page and its generated profile catalogue, run:

```bash
ruby _scripts/sync_makerworld_profiles.rb
```

The script paginates through every public profile for every model, retains only
profiles authored by `Myzhar`, writes `_data/makerworld_profiles.yml`, and gives
each project page the shared profile table. Run it before publishing when
profiles have changed.

## Dark and light theme

The site is dark by default. The button in the header switches to a light theme, for readers
who find a dark page hard to read, and the choice is remembered in the browser.

* `_sass/_mz-palette.scss`: the colours. `$mz-` colours are the same in both themes, `$ui-` colours change.
* `_sass/_mz-site.scss`: the rules, shared by both themes. Use the `$ui-` colours for anything on the page.
* `assets/css/main.scss` and `assets/css/light.scss`: the two stylesheets. The light one is loaded
  over the default one, only for the readers who chose it.
* `assets/js/theme-toggle.js`: the button.
* The header, the home banner and the footer have the same colour, `$ui-band`. The circuit drawing of the
  home banner has a copy for each theme, both made by `_scripts/make_home_circuit.py`: if you change
  `$ui-band`, change it there too.

### Page banners in the light theme

Banners stay dark in the light theme, with white text. When the banner image is a drawing on a dark
background, add `overlay_flip: true`: the light theme swaps its light and dark colours, with no second image.

```yaml
header:
  overlay_image: /assets/images/ros2/understanding-ros2-qos.jpg
  overlay_flip: true
```

Not for photos, which would look like negatives.

## Link preview image of a page

When a page is shared (Facebook, LinkedIn, X, Bluesky, ...), the preview shows
`header.og_image`, else `header.overlay_image`, else `header.image`, else `header.teaser`.
Every page with one of them also needs a description of that image for screen readers:

```yaml
header:
  overlay_image: /assets/images/ros2/understanding-ros2-qos.jpg
  teaser: /assets/images/ros2/understanding-ros2-qos.jpg
  og_image_alt: "ROS 2 QoS (Quality of Service): why your nodes don't talk, with a publisher and a subscriber"
```

* Describe what the image shows, including any title written on it, in at most 150 characters.
* Social platforms don't show SVG images. When the page image is an SVG, keep it for the page
  and add a 1600x840 PNG copy as `header.og_image`, saved next to the SVG with an `-og` suffix.
  Use PNG, not JPG: LinkedIn and the others compress the image again, and a JPG source
  ends up with blurred, fringed text. 1600 px is the largest side `optimize_images.py`
  leaves alone, and it keeps the text sharp on high-resolution screens.

The "Content checks" workflow (`_scripts/check_preview_images.py`) fails on pull
requests that leave a page without them. Run it locally with
`python3 _scripts/check_preview_images.py`.

### Theme reference

* <https://mmistakes.github.io/minimal-mistakes/>
* <https://github.com/mmistakes/mm-github-pages-starter>
* <https://ptc-it.de/add-favicon-to-mm-jekyll-site/>
* <https://www.aleksandrhovhannisyan.com/blog/how-to-add-a-copy-to-clipboard-button-to-your-jekyll-blog/>
* Make a table from csv file <https://jekyllrb.com/tutorials/csv-to-table/>

## Scripts

All the scripts that generate or check the site content are in `_scripts/` (Jekyll does not publish folders that start with `_`):

| Script | What it does | Run by |
|---|---|---|
| `update_front_matter_dates.py` | Sets `date` and `last_modified_at` of changed pages | "Update front matter dates" workflow |
| `update_tags.py` | Assigns tags and categories from `_data/tags.yml` | "Update front matter dates" workflow |
| `update_related_pages.py` | Writes the related pages in `_data/related.yml` | "Update front matter dates" workflow |
| `update_video_thumbnails.py` | Downloads YouTube thumbnails and titles (`_data/videos.yml`) | "Update front matter dates" workflow |
| `optimize_images.py`, `make_thumbnails.py` | Compress images and make the list thumbnails (`_data/thumbs.yml`) | "Update front matter dates" workflow |
| `build_fa_subset.py` | Builds the Font Awesome subset with the icons the site uses | "Update front matter dates" workflow |
| `check_preview_images.py` | Checks the link preview image of every page | "Content checks" workflow |
| `update_top_tutorials.py` | Updates the top tutorials from GoatCounter (`_data/top_tutorials.yml`) | "Top tutorials" workflow |
| `scheduled_pages_due.py` | Finds scheduled posts that are due and need a Pages build | "Publish scheduled pages" workflow |
| `make_home_circuit.py` | Draws the home banner circuit (dark and light SVG) | by hand |
| `ros2-teasers/make_teasers.py` | Makes the teaser images of the ROS 2 tutorials | by hand |
| `ros2-executors/make_diagrams.py` | Draws the animated diagrams of the ROS 2 executors tutorial | by hand |
| `sync_makerworld_profiles.rb` | Synchronizes the MakerWorld print profiles | by hand |

## Other

* <https://emojipedia.org/>
* <https://realfavicongenerator.net/>
* <https://docs.github.com/en/free-pro-team@latest/github/managing-files-in-a-repository/3d-file-viewer>

## License

This project is under license [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License][cc-by-nc-sa].

[cc-by-nc-sa]: http://creativecommons.org/licenses/by-nc-sa/4.0/
[cc-by-nc-sa-image]: https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png
