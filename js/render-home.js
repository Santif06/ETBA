function setText(id, value) {
  const element = document.getElementById(id);
  if (element) element.textContent = value;
}

export function renderHome(data) {
  const zones = new Set(
    data.equipos.map((team) => team.zona).filter((zone) => typeof zone === "string" && zone.trim()),
  );
  const dates = new Set(
    data.fixture.map((match) => match.fecha).filter((date) => date !== null && date !== undefined),
  );

  setText("summary-equipos", String(data.equipos.length));
  setText("summary-zonas", String(zones.size));
  setText("summary-fechas", String(dates.size));

  const rawTimestamp = data.institucional.actualizacion?.ultimaSync;
  let timestamp = "—";
  if (typeof rawTimestamp === "string" && rawTimestamp.trim()) {
    const parsedDate = new Date(rawTimestamp);
    if (!Number.isNaN(parsedDate.getTime())) {
      timestamp = new Intl.DateTimeFormat("es-AR", {
        dateStyle: "medium",
        timeStyle: "short",
        timeZone: "America/Argentina/Buenos_Aires",
      }).format(parsedDate);
    }
  }
  setText("ultima-sync", timestamp);
}