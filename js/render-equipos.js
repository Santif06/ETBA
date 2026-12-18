function createElement(tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function displayValue(value, fallback = "—") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

function createCrestFallback(team, message) {
  const fallback = createElement("div", "team-crest");
  fallback.setAttribute("role", "img");
  fallback.setAttribute("aria-label", `Escudo de ${team.nombre}: ${message.toLowerCase()}`);
  fallback.append(createElement("span", "team-crest-fallback", message));
  return fallback;
}

const TEAM_CREST_FILES = new Map([
  ["Chamakitos FC", "chamakitos.jpg.jpeg"],
  ["Popiteam", "popiteam.jpg.jpeg"],
  ["R8 FC", "r8_fc.jpg.jpeg"],
  ["Los Pibes del Magnasco", "los_pibes_del_magnasco.jpg.jpeg"],
  ["Todo Suela FC", "todo_suela.jpg.jpeg"],
  ["La Escena", "la_escena.jpg.jpeg"],
  ["Mekateam", "mekateam.jpg.jpeg"],
  ["Libano FC", "libano_fc.jpg.jpeg"],
  ["Blackout FC", "blackout.jpg.jpeg"],
  ["Mecánica FC", "mecanica_fc.jpg.jpeg"],
  ["Los Rega", "los_rega.jpg.jpeg"],
  ["Triple Y", "triple_y.jpg.jpeg"],
  ["Real OHM", "real_ohm.jpg.jpeg"],
]);

const TECHNICAL_SCHOOL_BY_TEAM = new Map([
  ["Popiteam", "Escuela Técnica N° 1 DE 4 “Otto Krause”"],
  ["Mekateam", "Escuela Técnica N° 1 DE 4 “Otto Krause”"],
  ["Mecánica FC", "Escuela Técnica N° 1 DE 4 “Otto Krause”"],
  ["Los Rega", "Escuela Técnica N° 1 DE 4 “Otto Krause”"],
  ["Real OHM", "Escuela Técnica N° 1 DE 4 “Otto Krause”"],
  ["Todo Suela FC", "Escuela Técnica N° 4 DE 5 “República del Líbano”"],
  ["Libano FC", "Escuela Técnica N° 4 DE 5 “República del Líbano”"],
  ["Chamakitos FC", "Escuela Técnica N° 25 DE 6 “Teniente 1° de Artillería Fray Luis Beltrán”"],
  ["R8 FC", "Escuela Técnica N° 25 DE 6 “Teniente 1° de Artillería Fray Luis Beltrán”"],
  ["La Escena", "Escuela Técnica N° 25 DE 6 “Teniente 1° de Artillería Fray Luis Beltrán”"],
  ["Blackout FC", "Escuela Técnica N° 25 DE 6 “Teniente 1° de Artillería Fray Luis Beltrán”"],
  ["Triple Y", "Escuela Técnica N° 25 DE 6 “Teniente 1° de Artillería Fray Luis Beltrán”"],
  ["Los Pibes del Magnasco", "Escuela Técnica N° 2 DE 9 “Osvaldo Magnasco”"],
]);

function renderTeamCrest(team) {
  const filename = TEAM_CREST_FILES.get(team.nombre);
  if (!filename) {
    return createCrestFallback(team, "Escudo pendiente");
  }

  const frame = createElement("div", "team-crest");

  const image = createElement("img", "team-crest-image");
  image.alt = `Escudo de ${team.nombre}`;
  image.loading = "lazy";
  image.decoding = "async";
  image.addEventListener(
    "error",
    () => frame.replaceWith(createCrestFallback(team, "Escudo no disponible")),
    { once: true },
  );
  image.src = `./imagenes/${filename}`;
  frame.append(image);
  return frame;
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
      createElement(
        "span",
        "",
        `Escuela técnica: ${TECHNICAL_SCHOOL_BY_TEAM.get(team.nombre) ?? displayValue(team.escuelaTecnica, "A confirmar")}`,
      ),
    );
    card.append(renderTeamCrest(team), heading, meta);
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

  if (typeof url !== "string" || !url.trim()) {
    return;
  }

  container.replaceChildren();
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

  const link = createElement("a", "contact-link", label);
  link.href = parsedUrl.href;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  container.append(link);
}

export function renderInstitutional(institutional, teams) {
  const about = document.getElementById("quienes-somos");
  if (
    about
    && typeof institutional.quienesSomos === "string"
    && institutional.quienesSomos.trim()
  ) {
    about.textContent = institutional.quienesSomos;
  }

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