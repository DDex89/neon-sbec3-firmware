// MAIN-58: standalone mathematical filter settling, no ECU or timing.
const D = 65280;
const rows = [];
let states = 0, comparisons = 0, affectedMinima = 0, affectedStates = 0;
let globalDisagreements = 0, maxExtra = 0, witness = null;
for (let m = 1; m <= 255; m++) {
  const variable = new Uint16Array(D + 1);
  const fixed = new Uint16Array(D + 1);
  const choice = new Uint8Array(D + 1);
  let maxVariable = 0, maxFixed = 0, larger = 0, extra = 0;
  for (let d = 1; d <= D; d++) {
    const k = Math.ceil(d / 256);
    let best = -1, bestc = m;
    for (let c = m; c <= 255; c++) {
      const next = Math.max(0, d - k * c);
      if (variable[next] > best) { best = variable[next]; bestc = c; }
      comparisons++;
    }
    variable[d] = 1 + best;
    choice[d] = bestc;
    fixed[d] = 1 + fixed[Math.max(0, d - k * m)];
    const delta = variable[d] - fixed[d];
    if (delta < 0) throw Error('constant path must be included');
    if (delta > 0) larger++;
    if (delta > extra) extra = delta;
    if (delta > maxExtra) {
      maxExtra = delta;
      const trajectory = adaptive => {
        let x = d;
        const path = [];
        while (x > 0) {
          const c = adaptive ? choice[x] : m;
          const next = Math.max(0, x - Math.ceil(x / 256) * c);
          path.push([x, c, next]); x = next;
        }
        return path;
      };
      witness = { minimum: m, distance: d, extra: delta, constant: trajectory(false), variable: trajectory(true) };
      if (witness.variable.length !== variable[d] || witness.constant.length !== fixed[d]) throw Error('witness length');
    }
    maxVariable = Math.max(maxVariable, variable[d]);
    maxFixed = Math.max(maxFixed, fixed[d]);
    states++;
  }
  if (larger) affectedMinima++;
  affectedStates += larger;
  if (maxVariable !== maxFixed) globalDisagreements++;
  rows.push({ minimum: m, maxFixed, maxVariable, larger, extra });
}
if (states !== D * 255 || comparisons !== D * 255 * 256 / 2) throw Error('incomplete domain');
console.log(JSON.stringify({ states, comparisons, affectedMinima, affectedStates, globalDisagreements, maxExtra, witness, rows }, null, 2));
