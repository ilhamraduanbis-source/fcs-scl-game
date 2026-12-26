// Exhaustive solver validating the 3 P0 counterexample puzzles.
// Board: 4x4, rows 0..3 (1..4 top-to-bottom), cols 0..3 (A..D left-to-right).

const COLS = ['A', 'B', 'C', 'D'];
const cellName = (idx) => `${COLS[idx % 4]}${Math.floor(idx / 4) + 1}`;
const rowOf = (idx) => Math.floor(idx / 4);
const colOf = (idx) => idx % 4;
const isInner = (idx) => rowOf(idx) >= 1 && rowOf(idx) <= 2 && colOf(idx) >= 1 && colOf(idx) <= 2;
const isCorner = (idx) => (rowOf(idx) === 0 || rowOf(idx) === 3) && (colOf(idx) === 0 || colOf(idx) === 3);
const isBorder = (idx) => !isInner(idx);
const isLeft = (idx) => colOf(idx) <= 1;
const isTop = (idx) => rowOf(idx) <= 1;
const touches = (a, b) => Math.abs(rowOf(a) - rowOf(b)) + Math.abs(colOf(a) - colOf(b)) === 1;
const quadrantOf = (idx) => (rowOf(idx) <= 1 ? 0 : 2) + (colOf(idx) <= 1 ? 0 : 1); // 0=TL, 1=TR, 2=BL, 3=BR

const PUZZLES = [
  {
    id: 'puzzle-1',
    title: 'Intersection',
    pieces: ['A', 'B', 'C'],
    premises: [
      { id: 'P1', label: 'A is in a corner', fn: (p) => isCorner(p.A) },
      { id: 'P2', label: 'B is in the inner 2×2', fn: (p) => isInner(p.B) },
      { id: 'P3', label: 'C shares A’s column and B’s row', fn: (p) => colOf(p.C) === colOf(p.A) && rowOf(p.C) === rowOf(p.B) },
    ],
    claim: {
      id: 'CLAIM',
      label: 'C is in the left half or the top half',
      fn: (p) => isLeft(p.C) || isTop(p.C),
    },
  },
  {
    id: 'puzzle-2',
    title: 'The Loop',
    pieces: ['A', 'B', 'C', 'D'],
    premises: [
      { id: 'P1', label: 'A touches B (up/down/left/right)', fn: (p) => touches(p.A, p.B) },
      { id: 'P2', label: 'B touches C (up/down/left/right)', fn: (p) => touches(p.B, p.C) },
      { id: 'P3', label: 'C touches D (up/down/left/right)', fn: (p) => touches(p.C, p.D) },
      { id: 'P4', label: 'A is in the inner 2×2 and D is on the border', fn: (p) => isInner(p.A) && isBorder(p.D) },
    ],
    claim: {
      id: 'CLAIM',
      label: 'A does not touch D',
      fn: (p) => !touches(p.A, p.D),
    },
  },
  {
    id: 'puzzle-3',
    title: 'Crossing Over',
    pieces: ['A', 'B', 'C', 'D'],
    premises: [
      { id: 'P1', label: 'A and B share one 2×2 quadrant', fn: (p) => quadrantOf(p.A) === quadrantOf(p.B) },
      { id: 'P2', label: 'C and D share a different 2×2 quadrant', fn: (p) => quadrantOf(p.C) === quadrantOf(p.D) && quadrantOf(p.C) !== quadrantOf(p.A) },
      { id: 'P3', label: 'B touches C (up/down/left/right)', fn: (p) => touches(p.B, p.C) },
      { id: 'P4', label: 'A is in the inner 2×2', fn: (p) => isInner(p.A) },
    ],
    claim: {
      id: 'CLAIM',
      label: 'D is on the outer border',
      fn: (p) => isBorder(p.D),
    },
  },
];

function forEachPlacement(pieces, cb) {
  const used = new Uint8Array(16);
  const pos = {};
  function rec(i) {
    if (i === pieces.length) {
      cb(pos);
      return;
    }
    const piece = pieces[i];
    for (let cell = 0; cell < 16; cell++) {
      if (used[cell]) continue;
      used[cell] = 1;
      pos[piece] = cell;
      rec(i + 1);
      used[cell] = 0;
    }
  }
  rec(0);
}

function fmt(pos, pieces) {
  return pieces.map((k) => `${k}:${cellName(pos[k])}`).join(' ');
}

let allPassed = true;

for (const pz of PUZZLES) {
  let total = 0;
  let premisesOnly = 0;
  let traps = 0;
  let counterexamples = 0;
  const sampleCounter = [];
  const sampleTrap = [];

  forEachPlacement(pz.pieces, (pos) => {
    total++;
    const premOk = pz.premises.every((pr) => pr.fn(pos));
    if (!premOk) return;
    premisesOnly++;
    const claimTrue = pz.claim.fn(pos);
    if (claimTrue) {
      traps++;
      if (sampleTrap.length < 3) sampleTrap.push(fmt(pos, pz.pieces));
    } else {
      counterexamples++;
      if (sampleCounter.length < 3) sampleCounter.push(fmt(pos, pz.pieces));
    }
  });

  // Redundancy check: dropping each premise should expand counterexamples
  const redundancy = pz.premises.map((drop) => {
    let without = 0;
    const kept = pz.premises.filter((p) => p.id !== drop.id);
    forEachPlacement(pz.pieces, (pos) => {
      if (kept.every((pr) => pr.fn(pos)) && !pz.claim.fn(pos)) without++;
    });
    return { id: drop.id, added: without - counterexamples };
  });

  const ok = counterexamples > 1 && traps > 0 && redundancy.every((r) => r.added > 0);
  if (!ok) allPassed = false;

  console.log(`\n=== ${pz.id}: ${pz.title} (${pz.pieces.length} pieces) ===`);
  console.log(`Total distinct placements: ${total}`);
  console.log(`Premises all true:         ${premisesOnly}`);
  console.log(`  Claim TRUE (traps):      ${traps}  e.g. ${sampleTrap.join(' | ')}`);
  console.log(`  Claim FALSE (solutions): ${counterexamples}  e.g. ${sampleCounter.join(' | ')}`);
  console.log(`Redundancy check (extra counterexamples if dropped): ${redundancy.map((r) => `${r.id}:+${r.added}`).join(', ')}`);
  console.log(`Status: ${ok ? 'PASS' : 'FAIL'}`);
}

if (!allPassed) {
  process.exit(1);
}
console.log('\nALL 3 PUZZLES PASSED EXHAUSTIVE VALIDATION.');
