const TABLES = [
  ["zonaA", "tabla-zona-a-body", "tabla-zona-a-empty"],
  ["zonaB", "tabla-zona-b-body", "tabla-zona-b-empty"],
  ["general", "tabla-general-body", "tabla-general-empty"],
];
const COLUMNS = ["pos", "equipo", "pg", "pe", "pp", "gf", "gc", "dg", "puntos", "clasif"];

function displayValue(value) {
  return value === null || value === undefined || value === "" ? "—" : String(value);
}

export function renderStandings(standings) {
  for (const [key, bodyId, emptyId] of TABLES) {
    const body = document.getElementById(bodyId);
    const empty = document.getElementById(emptyId);
    if (!body || !empty) continue;

    const rows = standings[key];
    body.replaceChildren();
    empty.hidden = rows.length > 0;
    for (const entry of rows) {
      const row = document.createElement("tr");
      if (entry.clasif) row.classList.add("is-qualified");
      for (const column of COLUMNS) {
        const cell = document.createElement("td");
        cell.textContent = displayValue(entry[column]);
        row.append(cell);
      }
      body.append(row);
    }
  }
}