// Standalone synthetic ADC scan acceptance model.
// No firmware, register mapping, hardware timing or external interfaces.
function run() {
  // Synthetic scan contract: snapshot at request, atomic publication at deadline.
  // Abstract ticks only. Not a model of any specific MCU or register map.
  class AdcScan {
    constructor() {
      this.tick = 0;
      this.pending = null;
      this.result = null;
      this.completed = 0;
    }
    start(selector, inputs, duration) {
      if (this.pending !== null) return false;
      if (!Number.isInteger(selector) || selector < 0 || selector > 7 ||
          !Number.isInteger(duration) || duration < 1 ||
          inputs.length !== 8 ||
          inputs.some(v => !Number.isInteger(v) || v < 0 || v > 255))
        throw new RangeError("invalid synthetic scan");
      this.pending = { selector, values: inputs.slice(), deadline: this.tick + duration };
      return true;
    }
    advance(delta) {
      if (!Number.isInteger(delta) || delta < 0) throw new RangeError("invalid tick delta");
      this.tick += delta;
      if (this.pending && this.tick >= this.pending.deadline) {
        this.result = { selector: this.pending.selector, values: this.pending.values.slice() };
        this.pending = null;
        this.completed++;
      }
    }
    get busy() { return this.pending !== null; }
    get ready() { return !this.busy && this.result !== null; }
    read() {
      return this.result === null ? null :
        { selector: this.result.selector, values: this.result.values.slice() };
    }
  }
  const counts = {};
  const check = (name, ok) => {
    if (!ok) throw new Error("FAIL " + name);
    counts[name] = (counts[name] || 0) + 1;
  };
  const equal = (r, selector, values) => r !== null &&
    r.selector === selector && r.values.length === values.length &&
    r.values.every((v, i) => v === values[i]);
  let histories = 0;
  for (let a = 0; a < 8; a++) for (let b = 0; b < 8; b++)
    for (const duration of [1, 2, 5]) for (const seed of [0, 41, 142, 255]) {
      const m = new AdcScan();
      const first = Array.from({length:8}, (_, i) => (seed + 17*i) % 256);
      const second = Array.from({length:8}, (_, i) => (seed + 29*i + 1) % 256);
      const expected = second.slice();
      check("initial_idle", !m.busy && !m.ready && m.read() === null);
      check("first_request", m.start(a, first, 1));
      check("first_pending", m.busy && !m.ready && m.read() === null);
      m.advance(1);
      check("first_completed", m.ready && !m.busy && m.completed === 1 && equal(m.read(), a, first));
      check("second_request", m.start(b, second, duration));
      second.fill((seed + 99) % 256);
      check("previous_result_retained", m.busy && !m.ready && equal(m.read(), a, first));
      check("busy_request_rejected", !m.start(a, first, 1));
      m.advance(duration - 1);
      check("before_deadline", m.busy && !m.ready && m.completed === 1 && equal(m.read(), a, first));
      m.advance(1);
      check("at_deadline", !m.busy && m.ready && m.completed === 2);
      check("snapshot_published", equal(m.read(), b, expected));
      const copy = m.read(); copy.values.fill(0); copy.selector = 99;
      check("read_copy_isolated", equal(m.read(), b, expected));
      m.advance(9);
      check("no_duplicate_completion", m.completed === 2 && m.ready && equal(m.read(), b, expected));
      histories++;
    }
  return { histories, assertions: Object.values(counts).reduce((a,b)=>a+b,0), counts };
}
console.log(JSON.stringify(run(), null, 2));
