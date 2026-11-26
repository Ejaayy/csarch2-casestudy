# Arcade artwork manifest

The built-in ImageGen tool generated the room using the supplied `download.webp` as its pixel-art reference. The wall sign, cabinet housings and reflected light belong to one 1672 × 941 composition. The application supplies the marquee lettering, diagnostic displays and animated start lamps.

| Runtime asset | Dimensions | Role |
| --- | --- | --- |
| `public/art/arcade-room.webp` | 1672 × 941 | Opaque room plate with blank monitors and lightboxes |
| `public/art/cabinet-01.webp` | 383 × 621 | Masked cyan cabinet at (274, 181) |
| `public/art/cabinet-02.webp` | 358 × 620 | Masked violet cabinet at (667, 181) |
| `public/art/cabinet-03.webp` | 385 × 620 | Masked pink cabinet at (1037, 181) |

Cabinet WebPs have transparent silhouettes so selection can lift the housing, controls, marquee and monitor together. Preserve the camera angle, overhead lighting and footprint when replacing a sprite. Register the marquee, CRT and lamp against the sprite's local pixel coordinates in `src/cabinets.ts`. A different room arrangement also needs matching reflections in the room plate.

## Generation prompt

Design a polished indie pixel-art game environment plate for a playable arcade station selector. 16:9 landscape. Use the supplied small arcade image as a STYLE reference for precise low-resolution chunky square pixel clusters, hard color steps, dark indigo shadows and sparse luminous edge highlights. Hand-authored 1990s adventure game environment, restrained 32-color palette. Clean, beautifully legible graphic silhouettes, avoid distress/grit/noisy dithering, no painterly texture. Straight-on camera looking at an intimate computer engineering lab retrofitted inside a Japanese arcade after hours. THREE large functional machines arranged horizontally, narrow gaps, all naturally planted on a blue tiled floor with elongated blocky cyan, violet, magenta reflections. Cabinets are main subject: occupy approx y=21% through 85%, centers x=24%,50%,76%. Squared upright machines with a hint of side panel depth, slightly differing sturdy industrial forms. First hard navy shell with luminous cyan bevels, middle violet, right raspberry pink. Each has a wide completely BLANK dark tinted rectangular marquee lightbox above a large front-facing almost rectangular dark blank CRT screen (screens will be filled by live game graphics). Clear joysticks, buttons, start lamp, metal base panel with neat coin door and prominent stencilled pixel numerals "01", "02", "03" respectively, functional little stripe decals. Warm restrained worn edges. Wall is deep cool navy blue brick, subtle cables, utility box on left, recessed vent on right, small "EXIT" light at far right. Upper center above machines is a modest SINGLE LINE illuminated old neon tube sign reading exactly "BINARY ARCADE", in geometric tubular all-caps letters, cyan BINARY and pink ARCADE, mounted on a dark plate with a wire trailing out. Sign only 25% of frame width and ~5% frame height. Quiet dark margins. Overhead horizontal conduits. Include space above, floor foreground. Only sign and unit numerals contain text. No poster logo. No sparkles. No HUD. No labels beneath machines. High artistic quality moody atmospheric believable spatial lighting, with cabinets the clearest brightest subject in the frame.

## Other assets

Press Start 2P is self-hosted through Fontsource. Copyright 2012 The Press Start 2P Project Authors. The SIL Open Font License is distributed in [the public license file](../public/licenses/press-start-2p.txt). [Font source](https://github.com/google/fonts/tree/main/ofl/pressstart2p)

The interface pictograms and diagnostic diagrams are project-authored SVGs. Ambient audio is synthesized at runtime.
