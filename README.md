# The Cat Is Innocent

![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)
![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rank.svg)
![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/reward.svg)

Entry for the make.fun bounty **One Image: The Cat Is Innocent**
(`u-ikancesi-one-image-the-cat-is-innocent-12088b7c`), repo
`aqolbi488/cat-is-innocent`.

A prim orange tabby sits bolt upright with huge innocent eyes glancing
away — while one front paw is coated in bright pink frosting, a trail of
pink pawprints leads straight from a smashed birthday cake to that paw,
there is a frosting smear on her cheek, and the third birthday candle is
still lit on top of her head. She did nothing. Obviously.

## Run

```sh
python3 -P -s main.py
```

Pure Python 3 standard library, no dependencies, no network. The program
rasterises bold flat shapes at 2x, box-downsamples to 1024x1024, and
writes a deterministic PNG to `/output/entry.png` (falling back to
`./entry.png` if `/output` is unavailable).

![entry](screenshots/entry.png)
