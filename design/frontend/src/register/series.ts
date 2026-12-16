/**
 * How the lines of a register plot are told apart: a colour of the categorical palette and a
 * dash pattern, by position (the chips above the plot use the same two).
 */
const COLORS = ['var(--cat-1)', 'var(--cat-6)', 'var(--cat-3)', 'var(--cat-2)', 'var(--cat-4)', 'var(--cat-7)']
const DASHES = [undefined, '6 3', '2 3', '8 3 2 3', '4 2', '1 3']

export function seriesColor(i: number): string { return COLORS[i % COLORS.length] }
export function seriesDash(i: number): string | undefined { return DASHES[i % DASHES.length] }
