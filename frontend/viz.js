"use strict";
(function (G) {
  const SPEC = [
    ["passport_no", "رقم الجواز", /^(?:passport|document)\s*(?:no\.?|number|n[°º])/i, "number"],
    ["surname", "اسم العائلة", /^(?:surname|family\s*name|last\s*name)\b/i, "name"],
    ["given_names", "الأسماء الأولى", /^(?:given\s*names?|first\s*names?|forenames?)\b/i, "name"],
    ["dob", "تاريخ الميلاد", /^(?:date\s*of\s*birth|birth\s*date)\b/i, "date"],
    ["expiry", "تاريخ الانتهاء", /^(?:date\s*of\s*expir[yea](?:tion)?|expir(?:y|ation)\s*date|valid\s*until)\b/i, "date"],
  ];
  const MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(" ");
  function iso(y, m, d) {
    y = Number(y); m = Number(m); d = Number(d);
    if (y < 1800 || y > 2199 || m < 1 || m > 12 || d < 1 || d > 31) return null;
    const dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d ? dt.toISOString().slice(0, 10) : null;
  }
  function norm(value, type) {
    const s = String(value || "").trim().toUpperCase();
    if (type === "number") {
      const n = s.replace(/\s+/g, "");
      return /^(?=.*\d)[A-Z0-9]{5,9}$/.test(n) ? n : null;
    }
    if (type === "name") {
      const n = s.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
      if (!/^[A-Z][A-Z .'<’-]*[A-Z]$/.test(n)) return null;
      return n.replace(/['’]/g, "").replace(/[ .<\-]+/g, " ");
    }
    let a = s.match(/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/);
    if (a) return iso(a[1], a[2], a[3]);
    a = s.match(/^(\d{1,2})[\s./-]+([A-Z]{3})[\s./-]+(\d{4})$/);
    if (a) return iso(a[3], MONTHS.indexOf(a[2]) + 1, a[1]);
    a = s.match(/^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$/);
    if (!a || (Number(a[1]) <= 12 && Number(a[2]) <= 12 && Number(a[1]) !== Number(a[2]))) return null;
    return Number(a[2]) > 12 ? iso(a[3], a[1], a[2]) : iso(a[3], a[2], a[1]);
  }
  function extract(data) {
    const found = {}, duplicate = new Set();
    const identify = text => SPEC.find(([, , pattern]) => pattern.test(text));
    // Only pair adjacent lines within a paragraph; don't use MRZ output to choose a VIZ reading.
    for (const block of data?.blocks || []) for (const p of block.paragraphs || []) {
      const lines = (p.lines || []).filter(x => x.text?.trim() && !/[<>]/.test(x.text));
      lines.forEach((l, i) => {
        const text = l.text.trim(), f = identify(text);
        if (!f) return;
        const [key, , pattern, type] = f;
        const inline = text.replace(pattern, "").replace(/^[\s:./–-]+/, "").trim();
        const next = lines[i + 1];
        const raw = inline || (next && !identify(next.text.trim()) ? next.text.trim() : "");
        const confidence = Math.min(l.confidence ?? 0, inline ? 100 : next?.confidence ?? 0);
        if (!raw || !norm(raw, type)) return;
        if (found[key] && norm(found[key].raw, type) !== norm(raw, type)) duplicate.add(key);
        found[key] = {raw, confidence: Math.max(confidence, found[key]?.confidence ?? 0)};
      });
    }
    for (const key of duplicate) delete found[key];
    return found;
  }
  function compare(readings, fields, uncertainMRZ = false) {
    return SPEC.map(([key, label, , type]) => {
      const viz = readings?.[key], mrz = fields?.[key] || "";
      const left = norm(viz?.raw, type), right = norm(mrz, type);
      let status = "unread";
      if (!uncertainMRZ && viz?.confidence >= 80 && left && right) {
        status = left === right ? "match" : type === "name" ? "review" : "different";
      }
      return {key, label, status, viz: viz?.raw || "", mrz};
    });
  }
  G.KashefVIZ = { extract, compare };
})(typeof globalThis === "object" ? globalThis : window);
