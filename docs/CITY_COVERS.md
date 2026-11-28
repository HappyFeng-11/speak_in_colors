# City cover production

Explore reads compressed color WebP photographs from assets/city-covers. A page visit performs no photo discovery, external image request or image transformation. Cities without a reviewed source or an installed cover keep the same 16:9 space.

## Add or update a city

1. Register the city name, state, municipal website and available themes in src/explore.py. Use the existing City and CoverStyle types. Run `python -m src.city_covers CITY --discover` to list homepage candidates followed by same-host gallery candidates. The discovery command respects robots rules, reports access failures and never selects a candidate based solely on its domain.
2. Inspect the composition and item-level rights record. For a suitable photo allowing derivative work and public display, record its URL, credit, rights page, license, original SHA-256 and descriptive alt text in Photograph. A manually selected official gallery item can supply these fields. For uncertain rights, portraits, advertisements or unsuitable imagery, keep the placeholder and set fallback_reason. When replacing a source, assign a new cover filename so new attribution can never describe a previous image.
3. In the production environment install requirements-covers.txt. Run `python -m src.city_covers CITY`. The build checks the downloaded bytes against the reviewed digest; the cached input supports offline regeneration. The CLI preserves the finished cover unless explicitly invoked with --refresh. Use the same style configuration for every city.
4. Compare the original and derivative at both full and card size before accepting a new style. Version the rights record, source and generated image together.

## Current photographs

All covers are center-cropped to 960 × 540 using Lanczos resampling and encoded at WebP quality 82 with their source color profile when available. The original JPEGs are pinned by SHA-256. Asset preparation uses Pillow and requests.

- San Francisco: Golden Gate Bridge, U.S. National Park Service (individual photographer unlisted), 2014. The [item record](https://www.nps.gov/npgallery/AssetDetail/45c2b5b6090d4296ab89007532afac9e) specifies public domain.
- Berkeley: Sather Gate detail, Carol M. Highsmith, Library of Congress Prints and Photographs Division, LC-DIG-highsm-21325. See the [catalog record](https://www.loc.gov/item/2013631785/) and [Highsmith rights statement](https://wwws.loc.gov/rr/print/res/482_high.html). Municipal homepage photos lacked verified item-specific reuse terms in this review.
- Oakland: downtown skyline seen from Lake Merritt, JananaBanana, October 2006. The municipal discovery request returned HTTP 403. The photographer released this separate photograph into the public domain in the [file record](https://commons.wikimedia.org/wiki/File:OaklandSkyline3.jpg).

Photo availability is independent of Atlas data availability.

The three original JPEGs were downloaded on 2026-11-27 (America/Los_Angeles). src/explore.py records the actual download URL, author or rights holder, rights-record URL and pinned digest. Original bytes are under assets/city-covers/sources/<sha256>.jpg and served derivatives are assets/city-covers/{sf,berkeley,oakland}.webp. Explore lists photo credits and About credits NPS alongside the reused SF image. Retain those credits when publishing cropped derivatives.
