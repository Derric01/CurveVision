/**
 * Which file the frame on screen came from.
 *
 * The frame bar said `3 / 120` and nothing else. On a task of a thousand photographs that
 * is not enough to act on: an annotator who finds a corrupt, mislabelled or duplicated
 * image cannot report it, because "image 47" means nothing to whoever assembled the
 * dataset, and cannot cross-reference it against the source directory. CVAT names the file
 * in its editor for the same reason.
 *
 * The name is also ambiguous in a second way this fixes. A task of images is split into
 * jobs of 1,000 frames, and the bar counts from 1 *within the job* — so frame 3 of job 2
 * is the task's frame 1003, and two annotators on the same task can mean different
 * pictures by "frame 3". The absolute number goes in the detail line rather than the bar,
 * where it would be noise for the common case of a single job.
 *
 * `GET /tasks/{id}/frames/{n}` has carried all of this since the first release and had no
 * caller in the application until now -- an uncalled client method being, as `handoff.md`
 * puts it, this codebase's most reliable tell for a feature complete everywhere except
 * where a person could reach it.
 */

import type { FrameInfo } from '@/api/types';

/** How many characters of a file name the bar shows before eliding the middle. */
export const NAME_BUDGET = 28;

/**
 * Shorten a name to `budget` characters, keeping both ends.
 *
 * The head and the tail are what identify a file: a locally-imported task keeps its
 * directories (`nested/c_third.png`), and a camera dump is a long shared prefix with the
 * only distinguishing digits at the end (`DSC_0001.jpg`). Truncating either end alone
 * throws away exactly what tells two frames apart, so the middle goes instead.
 */
export function shortenName(name: string, budget: number = NAME_BUDGET): string {
  if (name.length <= budget) return name;
  // Three characters go to the ellipsis. The tail gets the larger half, because an
  // extension plus a sequence number lives there.
  const usable = Math.max(budget - 1, 2);
  const tail = Math.ceil(usable / 2);
  const head = usable - tail;
  return `${name.slice(0, head)}…${name.slice(name.length - tail)}`;
}

export interface FrameSourceDescription {
  /** What the bar shows: the file name, elided in the middle if it is long. */
  label: string;
  /** The `title`: the whole name, the pixel size, and where the frame sits. */
  detail: string;
  /** True when the label is elided, so the full name is only in `detail`. */
  elided: boolean;
}

/**
 * Describe the frame on screen, for the bar and its tooltip.
 *
 * `startFrame` is the job's first frame, so a job that does not start at 0 can say which
 * frame of the *task* this is. `mediaKind` decides whether the offset is worth showing:
 * for images it is always 0 and says nothing, for a video it is the frame's position
 * inside the clip, which is what a person would quote to a video tool.
 */
export function describeFrameSource({
  info,
  frame,
  startFrame,
  mediaKind,
}: {
  info: FrameInfo | undefined;
  frame: number;
  startFrame: number;
  mediaKind: 'image' | 'video' | undefined;
}): FrameSourceDescription | null {
  if (!info || !info.name) return null;

  const parts: string[] = [info.name];
  if (info.width !== null && info.height !== null) {
    parts.push(`${info.width}×${info.height}`);
  }
  if (mediaKind === 'video') {
    // 1-based, as every frame number the editor shows is since iteration 102l.
    parts.push(`frame ${info.offset + 1} of this file`);
  }
  if (startFrame > 0) {
    // Only worth saying when the job is not the whole task; otherwise it restates the bar.
    parts.push(`frame ${frame + 1} of the task`);
  }

  const label = shortenName(info.name);
  return { label, detail: parts.join(' · '), elided: label !== info.name };
}
