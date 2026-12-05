// Documentary reference aggregation only; not CPU execution or bus timing.
// Nonfixed references never acquire a guessed scalar.
export function accountReferenceRows(rows) {
  if (!Array.isArray(rows)) throw new TypeError("Expected reference rows");
  const nonfixedKinds = new Set(["conditional_reference","parameterized_reference","entry_only_reference","restricted_source_order","restricted_iteration","not_applicable"]);
  let fixedCount=0, fixedSubtotalClt=0, nonfixedCount=0;
  for (const row of rows) {
    if (!row || typeof row !== "object") throw new TypeError("Invalid reference row");
    if (row.kind === "fixed") {
      if (!Number.isSafeInteger(row.fixed_clt) || row.fixed_clt <= 0 || row.fixed_clt % 2 !== 0) throw new RangeError("Invalid fixed reference scalar");
      fixedSubtotalClt += row.fixed_clt;
      if (!Number.isSafeInteger(fixedSubtotalClt)) throw new RangeError("Reference sum exceeds exact integer range");
      fixedCount++;
    } else {
      if (!nonfixedKinds.has(row.kind) || row.fixed_clt !== null) throw new TypeError("Invalid nonfixed reference row");
      nonfixedCount++;
    }
  }
  return {fixedCount,nonfixedCount,fixedSubtotalClt,totalClt:nonfixedCount===0?fixedSubtotalClt:null};
}
