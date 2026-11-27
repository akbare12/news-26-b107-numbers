# The World in One Day — Thursday 26 November 2026

[![news-26-b107-numbers](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b107-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b107-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**,
for the make.fun bounty
[`news-image-20261126`](https://make.fun/bounty/news-image-20261126)
— **50 stories across 10 regions** on a single 1024×1024 newspaper front page.

## The day in three stories

1. **Macy's 100th Thanksgiving Parade postponed** — the centenary parade in
   New York is pushed to Saturday 28 Nov, the first weather postponement in
   the parade's history, as an East Coast storm brings 60 mph gusts. [C]
2. **Hormuz: IRGC claims two tankers hit by mines** — Tehran claims a
   supertanker carrying over 2 million barrels was among two tankers hit
   near Khasab. The claim is unverified. [CL]
3. **Trump tariff salvo sparks a global rebound** — European and Asian shares
   rise as the new US tariffs on 14 partners are judged milder than feared
   and will not stack on the July duties. [C]

Each hero carries a WHY IT MATTERS line. Every card and every ALSO item is
tagged `[C]` confirmed, `[R]` reported, or `[CL]` claim, and a DATE CHECK
strip states what the day is — and what was deliberately left out because
it happened on another day (COP31 collapse on 22 Nov, Shenzhou-24 on
25 Nov, the Cairo tanker blast on 25 Nov, the Cartagena hostages on
25 Nov, the Australia–Solomon pact on 25 Nov, UK energy prices on
25 Nov, the Huawei verdict on 24 Nov).

## Layout (V103)

Masthead · DATE CHECK · ALSO strip in 3 columns (37 items) · hero 1
full-width with balloon art · heroes 2 + 3 side by side (tanker at sea,
rising market chart) · 10 cards in 5 columns × 2 rows · world map
(10 regions, dots on land) + six-beat timeline · sources footer.
Bogor's flooded gold mine — 13 dead, 13 missing — is a card.

## How it runs

`gen.py` (Pillow, build time only) renders `entry.png`. `main.py` is
standard-library only: it copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` and verifies size and sha256.

```sh
python3 gen.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
