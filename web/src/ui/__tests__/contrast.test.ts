/**
 * Every text colour the application uses has to be readable on the surfaces it sits on.
 *
 * This is not a matter of taste: WCAG 2.1 AA asks for 4.5:1 for body text, and
 * `text-ink-600` was 2.69:1 on the dark background and 2.52:1 on the light one. It was
 * used for 28 pieces of real text -- issue timestamps, comment authors, "Nothing open on
 * this job", input placeholders -- all of which were close to invisible to anyone whose
 * eyes are not young and whose screen is not good.
 *
 * It could not be fixed by darkening the token: no value passes AA on all three surfaces
 * while staying visually distinct from `ink-500`. The palette simply had one muted tier
 * more than a readable design can carry, and the tier that went is the unreadable one.
 * Where two levels of muted text are genuinely wanted, size and weight already separate
 * them, which is the better tool for it anyway.
 *
 * The tokens are parsed out of `index.css` rather than copied here, so this test fails if
 * somebody changes a colour rather than quietly going out of date.
 */

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const CSS = readFileSync(fileURLToPath(new URL('../../index.css', import.meta.url)), 'utf8');

/** `--ink-500: 128 128 128;` -> [128, 128, 128], for one theme's block. */
function tokens(block: string): Record<string, [number, number, number]> {
  const found: Record<string, [number, number, number]> = {};
  for (const match of block.matchAll(/--([a-z]+-\d+):\s*(\d+)\s+(\d+)\s+(\d+);/g)) {
    found[match[1]!] = [Number(match[2]), Number(match[3]), Number(match[4])];
  }
  return found;
}

function luminance([r, g, b]: [number, number, number]): number {
  const channel = (value: number) => {
    const v = value / 255;
    return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
}

function contrast(fg: [number, number, number], bg: [number, number, number]): number {
  const [hi, lo] = [luminance(fg), luminance(bg)].sort((a, b) => b - a) as [number, number];
  return (hi + 0.05) / (lo + 0.05);
}

const LIGHT_START = CSS.indexOf("[data-theme='light']");
const THEMES = {
  dark: tokens(CSS.slice(0, LIGHT_START)),
  light: tokens(CSS.slice(LIGHT_START)),
};

/** WCAG 2.1 AA, normal-size text. */
const AA = 4.5;

//: The surfaces text is drawn on: the page, a card, and a panel inside one.
const SURFACES = ['ink-950', 'ink-900', 'ink-850'];

//: Every token used as a text colour in the application. `ink-600` is deliberately absent
//: -- it is a border colour now, and `text-ink-600` must not come back.
const TEXT_TOKENS = ['ink-100', 'ink-200', 'ink-300', 'ink-400', 'ink-500'];

describe('text colours meet WCAG AA on every surface', () => {
  for (const [theme, palette] of Object.entries(THEMES)) {
    for (const token of TEXT_TOKENS) {
      for (const surface of SURFACES) {
        it(`${theme}: ${token} on ${surface}`, () => {
          const fg = palette[token];
          const bg = palette[surface];
          expect(fg, `${token} missing from the ${theme} palette`).toBeDefined();
          expect(bg, `${surface} missing from the ${theme} palette`).toBeDefined();
          expect(contrast(fg!, bg!)).toBeGreaterThanOrEqual(AA);
        });
      }
    }
  }

  it('both themes define the same tokens', () => {
    expect(Object.keys(THEMES.dark).sort()).toEqual(Object.keys(THEMES.light).sort());
  });
});
