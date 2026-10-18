---
workflow: general-video
flow: automation
storyboard: no
message: "Loue ton 2 roues sur Patong — réserve sur WhatsApp ou Snap."
destination: snapchat
aspect: 1080x1920
language: fr
length: 10s
---

## Intent

"Pro" art direction built only from the owner's AI-made poster (no logo file, no photos):
1. Hook (0–1.9s): darkness, the three bikes' headlights ignite one by one with an
   engine start, then light reveals the sunset, logo and "Location 2 roues · Patong".
2. Fleet (1.8–6.7s): one scene per bike, cut-out in front of the out-of-focus sunset
   (parallax), live type (brand / model / category), headlight flash on arrival.
3. CTA (6.6–10s): logo, "Réserve ton 2 roues", the trio, WhatsApp + Snapchat pills,
   final headlight flash.

## Assets

- assets/affiche.jpg — the poster (HD screenshot, phone bars cropped).
- assets/{adv160,xadv750,mt07}.png — bike cut-outs (rembg isnet-general-use), tools/cutout.py.
- assets/logo.png, icon-*.png — cut from the poster, tools/brand_assets.py.
- assets/fonts — Barlow Condensed (SIL OFL, via @fontsource).
- assets/sfx.wav — synthesised soundtrack, tools/build_sfx.py.

## Notes

- Categories (scooter / maxi-scooter / roadster) are the only added wording; no prices or claims.
- Key text kept between y 160 and 1660 (Snapchat UI).
