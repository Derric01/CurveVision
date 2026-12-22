import { describe, expect, it } from 'vitest';
import { NAME_BUDGET, describeFrameSource, shortenName } from '../frameSource';
import type { FrameInfo } from '@/api/types';

function info(overrides: Partial<FrameInfo> = {}): FrameInfo {
  return {
    frame: 0,
    asset_id: 'a1',
    name: 'frame_000.png',
    width: 1920,
    height: 1080,
    offset: 0,
    media_url: '/api/v1/tasks/t/frames/0/data',
    thumbnail_url: null,
    ...overrides,
  };
}

describe('shortenName', () => {
  it('leaves a name that fits alone', () => {
    expect(shortenName('frame_000.png')).toBe('frame_000.png');
    expect(shortenName('a'.repeat(NAME_BUDGET))).toBe('a'.repeat(NAME_BUDGET));
  });

  it('elides the middle, keeping both ends', () => {
    const name = '2024-07-14-survey-run-3/DSC_04871.jpg';
    const shortened = shortenName(name, 20);
    const pieces = shortened.split('…');
    const head = pieces[0] ?? '';
    const tail = pieces[1] ?? '';

    expect(shortened).toHaveLength(20);
    expect(shortened).toContain('…');
    // Both ends are genuinely the name's own ends, not a re-rendering of it. The head
    // identifies the directory and the tail the frame, which is what tells two apart.
    expect(head.length).toBeGreaterThan(0);
    expect(name.startsWith(head)).toBe(true);
    expect(name.endsWith(tail)).toBe(true);
    expect(tail.endsWith('.jpg')).toBe(true);
  });

  it('never returns more than the budget', () => {
    for (const length of [30, 60, 200]) {
      expect(shortenName('x'.repeat(length), 24)).toHaveLength(24);
    }
  });

  it('gives the tail the larger half when they cannot be equal', () => {
    // A budget of 8 leaves 7 characters to split: the extension end gets the extra one,
    // because that is where a sequence number and a suffix live.
    expect(shortenName('abcdefghijkl', 8)).toBe('abc…ijkl');
  });
});

describe('describeFrameSource', () => {
  it('is null until the frame info has arrived', () => {
    expect(
      describeFrameSource({ info: undefined, frame: 0, startFrame: 0, mediaKind: 'image' }),
    ).toBeNull();
  });

  it('is null for a frame whose file has no name', () => {
    expect(
      describeFrameSource({ info: info({ name: '' }), frame: 0, startFrame: 0, mediaKind: 'image' }),
    ).toBeNull();
  });

  it('shows the name and puts the pixel size in the detail', () => {
    const described = describeFrameSource({
      info: info(),
      frame: 0,
      startFrame: 0,
      mediaKind: 'image',
    });

    expect(described?.label).toBe('frame_000.png');
    expect(described?.detail).toBe('frame_000.png · 1920×1080');
    expect(described?.elided).toBe(false);
  });

  it('omits the size for media whose dimensions are unknown', () => {
    const described = describeFrameSource({
      info: info({ width: null, height: null }),
      frame: 0,
      startFrame: 0,
      mediaKind: 'image',
    });

    expect(described?.detail).toBe('frame_000.png');
  });

  it('says where the frame sits inside a video, 1-based like the rest of the editor', () => {
    const described = describeFrameSource({
      info: info({ name: 'clip.mp4', offset: 41 }),
      frame: 41,
      startFrame: 0,
      mediaKind: 'video',
    });

    expect(described?.detail).toContain('frame 42 of this file');
  });

  it('does not mention an offset for images, where it is always zero', () => {
    const described = describeFrameSource({
      info: info(),
      frame: 0,
      startFrame: 0,
      mediaKind: 'image',
    });

    expect(described?.detail).not.toContain('of this file');
  });

  it('names the task-wide frame when the job does not start at zero', () => {
    // The bar counts from 1 within the job, so frame 3 of job 2 is the task's frame 1003.
    const described = describeFrameSource({
      info: info({ name: 'frame_1002.png' }),
      frame: 1002,
      startFrame: 1000,
      mediaKind: 'image',
    });

    expect(described?.detail).toContain('frame 1003 of the task');
  });

  it('stays quiet about the task-wide frame for a single-job task', () => {
    const described = describeFrameSource({
      info: info(),
      frame: 2,
      startFrame: 0,
      mediaKind: 'image',
    });

    expect(described?.detail).not.toContain('of the task');
  });

  it('keeps the whole name in the detail when the label is elided', () => {
    const long = '2024-07-14-survey-run-3/DSC_04871-east-transect.jpg';
    const described = describeFrameSource({
      info: info({ name: long }),
      frame: 0,
      startFrame: 0,
      mediaKind: 'image',
    });

    expect(described?.elided).toBe(true);
    expect(described?.label).not.toBe(long);
    // The point of the tooltip: whatever the bar had to drop is still readable.
    expect(described?.detail).toContain(long);
  });
});
