# Asset credits and provenance

## Cover illustration

`assets/cover-landscape.png` was generated for Bible Study Guide using the built-in image-generation tool on 2026-12-04. It is an artistic evocation of Judean hills, a path, olive trees, a scroll, and a distant city. It is not evidence for the appearance of Jerusalem in any particular period. The exact generation prompt is retained in `source/data/cover-provenance.json`.

## Book and chapter opening paintings

Edition 1.1 adds 116 original illustrations: one for each of the 66 books and one for each of Genesis's 50 expanded chapters. They were generated with the built-in image-generation tool in a consistent watercolor and engraved-detail style. Subjects, Scripture anchors, exact prompts, and intended placement are recorded in `source/data/artwork-plan.json`. The finished assets used by HTML and PDF are in `assets/paintings`.

Edition 1.2 adds forty Exodus chapter paintings in the same visual style, bringing the total to 156 opening illustrations. Every new painting received a visual review against its Scripture anchor. Chapter 39 was corrected with the image-generation editing tool so that the breastplate shows twelve stones in four rows of three (Exodus 39:10–14). The correction prompt is retained with that image's artwork record; the independent review is recorded in `source/data/artwork-validation-exodus.json`.

The paintings are artistic interpretations of biblical settings and themes. They do not establish archaeological appearances, exact ancient routes, or the physical appearance of named people. Some images combine related themes into a single symbolic composition. Generated PNGs are encoded as high-quality JPEGs for the release without changing their composition or subject matter. The included JPEGs are the complete image assets used by the guide; regenerating from a prompt can produce a different illustration.

## Original diagrams and maps

Every SVG in `assets` is an original diagram generated from `source/scripts/make_assets.py`. The book-reading diagrams reproduce the chapter divisions and descriptions in the corresponding Markdown Structure table. They are editorial aids, not additions to the KJV text.

Edition 1.2 contains 85 SVG figures, including a new Exodus literary-sequence diagram and a Passover-to-Christ reference diagram. The latter distinguishes the New Testament's explicit identification of Christ as Passover from further sacrificial and memorial connections. These are structured, text-based figures, not generated pictorial claims. The patriarchal map's Ur label was moved to improve readability; its location remains explicitly identified as the southern proposal.

The maps use approximate positions and deliberately simplified geographical shapes. No third-party basemap, cartographic photograph, proprietary ministry chart, or video frame is included. Scriptural locations and journeys are identified in each map's caption. Connecting lines in the patriarchal map do not establish exact ancient travel routes. Tribal-region callouts point to approximate representative areas; they do not establish surveyed boundaries. Historical and modern political borders are not asserted.

The thematic diagrams label the biblical passages underlying their relationships. Eschatological sequence diagrams reflect the preferred interpretive framework; they are not dated predictions or proportional timelines.

## Fonts

DejaVu Serif and DejaVu Sans are included for consistent offline rendering. Their upstream license and notices are retained without alteration in `assets/fonts/LICENSE.txt`.

## Scripture and commentary

The KJV PCE source is Mark's previously supplied file. The distribution site's publishing permission is linked in the guide's source notes. The original file has not been modified. Commentary, study questions, and editorial summaries were prepared for this project. Official teacher sources are linked and briefly attributed; their articles, videos, logos, audio, and proprietary artwork are not bundled.

This guide has no endorsement from Robert Breaker, The Cloud Church, Chuck Missler, or Koinonia House.

## Leviticus additions in 1.3.0

Twenty-seven chapter-opening paintings bring the opening-art total to 183. All were inspected against their chapter anchors. Image-generation edits clarified the male bull in chapter 1, cooked lamb in chapter 7, and ordinary priestly linen in chapter 13. Prompts, correction notes, PNG source hashes, dimensions, and review scope are recorded in the artwork plan and Leviticus provenance/review JSON files.

Fifteen original Leviticus SVG diagrams bring the SVG total to 100. Their editable generator, precise KJV anchors, captions, teaching notes, and interpretive limits are included. No ministry chart was copied. See source/data/leviticus-visuals.json and source/LEVITICUS-VISUAL-ATLAS.md.


## Painted Atlas v1 map reference — 2026-12-05

Mark approved the Exodus geographic sample as the default style for future Bible
maps. The original cartographic layout, exact PNG/SVG/HTML, generators and inputs
are preserved in [the map reference package](maps/painted-atlas-v1/README.md).
Terrain: GMRT, CC BY 4.0, reprojected, shaded and colored; land/lakes/rivers:
Natural Earth, public domain; coordinate references: UNESCO, Getty TGN and
GeoNames (CC BY 4.0); DejaVu Serif fonts with their original license. Full source
URLs, transformation notes and identity hashes accompany the package. The
user-supplied example map is not reproduced. No new map subjects have begun.
