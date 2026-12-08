# Printer Margin Test Pages

Full-bleed test pages for measuring a printer's **non-printable margins** so
custom printouts (payment slips, labels, reports) can be positioned accurately
on the printable area.

Every PDF is exactly its nominal paper size with content starting at the
physical page origin (0,0) — i.e. edge to edge, full bleed. Print one, then
measure from the paper edge to the first printed mark: whatever is missing at
the edges is the printer's clip zone.

## What's on each page

| Element | Purpose |
|---|---|
| Rulers on all four edges | 1 mm ticks, longer every 5 mm, numbered every 10 mm. The "0" of each ruler sits at the physical page edge, so the **first tick number that survives printing is that side's margin**. |
| Concentric frames at 2/4/6/8/10 mm | Quick visual read of which edge bands got clipped (full & medium pages). |
| Corner registration crosshairs | Missing/clipped arms confirm edge clipping; asymmetric loss reveals skew. |
| Red scale bar(s) | Accuracy guard. If the red bar does not measure its labelled length on paper, the driver is rescaling ("fit to page") — fix scaling before trusting margin readings. |
| Title + instructions | On full-size pages only (no room on small media). |

## Files

| File | Size | Layout mode | Scale bars |
|---|---|---|---|
| `margin_test_4x1.pdf`   | 101.6 × 25.4 mm  | tiny   | 25 mm |
| `margin_test_4x1.5.pdf` | 101.6 × 38.1 mm  | tiny   | 25 mm |
| `margin_test_4x2.pdf`   | 101.6 × 50.8 mm  | tiny   | 25 mm |
| `margin_test_4x3.pdf`   | 101.6 × 76.2 mm  | medium | 50 mm |
| `margin_test_4x4.pdf`   | 101.6 × 101.6 mm | medium | 50 mm |
| `margin_test_4x6.pdf`   | 101.6 × 152.4 mm | medium | 50 mm |
| `margin_test_4x8.pdf`   | 101.6 × 203.2 mm | medium | 50 mm |
| `margin_test_letter.pdf`| 215.9 × 279.4 mm | full   | 100 + 50 mm |
| `margin_test_legal.pdf` | 215.9 × 355.6 mm | full   | 100 + 50 mm |
| `margin_test_a4.pdf`    | 210.0 × 297.0 mm | full   | 100 + 50 mm |

Layout modes (chosen automatically by smallest page side):

- **full** (≥ 150 mm): rulers + frames + crosshairs + dual scale bars + title/instructions.
- **medium** (60–150 mm): rulers + frames + crosshairs + one 50 mm bar + size title.
- **tiny** (< 60 mm): rulers + crosshairs + 25 mm bar + size label (shortened ticks so they don't consume the page).

## How to use

1. **Set up the paper.** For non-standard sizes (4×1 … 4×8), define a custom
   paper size in the printer driver / tray settings first, otherwise the driver
   letterboxes the page onto Letter and you'll measure the driver, not the printer.
2. **Print at 100% / "Actual size".** Never "Fit to page", "Shrink to fit", or
   automatic centring. If the model offers borderless vs. margin modes, print
   once per mode — that variation is part of what you're mapping.
3. **Verify scaling first.** Measure the red bar with a steel rule. Not exactly
   the labelled length → fix driver scaling and reprint.
4. **Read the margins.** Per side, measure from the physical paper edge to the
   **first printed tick mark**; that distance is the non-printable margin.
   Cross-check with the concentric frames and corner crosshairs.
5. **Repeat per printer model / tray.** Margins differ between models and are
   often larger top/bottom than left/right. Typical lasers: ~4–6 mm; inkjets
   vary, and "borderless" mode reaches closer to the edge.

Record the four numbers per printer, then feed them into report layouts so
content never lands in the clip zone.

## Regenerating / customizing

Requires Python 3 + `reportlab` (Ghostscript optional, for previews):

```sh
python3 make_margin_test.py        # writes all margin_test_*.pdf in this dir
```

- Add a size: append `(tag, width_in, height_in)` to `SIZES`.
- Rename a full-page title: edit the `TITLES` dict (keyed by tag).
- Tune density per mode: `config_for()` controls tick lengths, fonts, frame/
  bar presence, and scale-bar lengths.

Optional preview render:

```sh
gs -q -dNOPAUSE -dBATCH -sDEVICE=png16m -r200 -sOutputFile=preview.png margin_test_4x1.pdf
```