function createElement(tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function displayValue(value, fallback = "—") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

export function renderTeams(teams) {
  const container = document.getElementById("team-list");
  if (!container) return;

  const cards = document.createDocumentFragment();
  for (const team of teams) {
    const card = createElement("article", "team-card");
    const heading = createElement("div", "team-card-heading");
    heading.append(
      createElement("h3", "", displayValue(team.nombre)),
      createElement("span", "team-zone", `Zona ${displayValue(team.zona)}`),
    );

    const meta = createElement("p", "team-card-meta");
    const playerCount = Number.isFinite(team.jugadores)
      ? `${team.jugadores} ${team.jugadores === 1 ? "jugador" : "jugadores"}`
      : "Plantel: —";
    meta.append(
      createElement("span", "", `Plantel: ${playerCount}`),
      createElement("span", "", `Estado: ${displayValue(team.estado)}`),
      createElement("span", "", `Escuela técnica: ${displayValue(team.escuelaTecnica, "A confirmar")}`),
    );
    card.append(heading, meta);
    cards.append(card);
  }
  if (teams.length === 0) {
    cards.append(createElement("p", "empty-state", "No hay equipos para mostrar."));
  }
  container.replaceChildren(cards);
}

function renderContact(elementId, url, label) {
  const container = document.getElementById(elementId);
  if (!container) return;
  container.replaceChildren();

  if (typeof url !== "string" || !url.trim()) {
    container.textContent = "No disponible";
    return;
  }

  let parsedUrl;
  try {
    parsedUrl = new URL(url);
  } catch {
    container.textContent = url;
    return;
  }
  if (parsedUrl.protocol !== "https:" && parsedUrl.protocol !== "http:") {
    container.textContent = url;
    return;
  }

  const link = createElement("a", "", label);
  link.href = parsedUrl.href;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  container.append(link);
}

export function renderInstitutional(institutional, teams) {
  const about = document.getElementById("quienes-somos");
  if (about) about.textContent = displayValue(institutional.quienesSomos, "Información institucional no disponible.");

  const technicalSchools = [...new Set(
    teams
      .map((team) => team.escuelaTecnica)
      .filter((school) => typeof school === "string" && school.trim()),
  )];
  const school = document.getElementById("escuela-tecnica");
  if (school) school.textContent = technicalSchools.length ? technicalSchools.join(", ") : "A confirmar";

  renderContact("whatsapp-contacto", institutional.whatsappUrl, "Abrir WhatsApp");
  renderContact("instagram-contacto", institutional.instagramUrl, "Ver Instagram");
}