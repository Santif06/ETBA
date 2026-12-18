function createElement(tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function displayValue(value, fallback = "—") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

function renderMatch(match) {
  const card = createElement("article", "match-card");
  card.append(
    createElement("span", "match-team match-team-home", displayValue(match.local)),
  );

  const isFinished = match.estado === "FINALIZADO";
  const score = isFinished
    ? `${displayValue(match.gl)} - ${displayValue(match.gv)}`
    : "—";
  card.append(createElement("span", "match-score", score));
  card.append(createElement("span", "match-team", displayValue(match.visitante)));
  const zoneLabel = match.zona === "INTERZONAL" ? "INTERZONAL" : `Zona ${displayValue(match.zona)}`;
  card.append(createElement("span", "match-zone", zoneLabel));
  card.append(
    createElement(
      "span",
      `match-status ${isFinished ? "match-status-finished" : "match-status-pending"}`,
      displayValue(match.estado, "PENDIENTE"),
    ),
  );
  if (match.mvp) {
    card.append(createElement("span", "match-mvp", `MVP: ${String(match.mvp)}`));
  }

  return card;
}

function latestDate(matches) {
  return matches.reduce((latest, match) => {
    const date = match.fecha;
    if (date === null || date === undefined || date === "") return latest;
    return latest === null || Number(date) > Number(latest) ? date : latest;
  }, null);
}

function latestDateWithResults(matches) {
  return latestDate(matches.filter((match) => match.estado === "FINALIZADO"));
}

export function renderFixture(container, matches, selectedDate) {
  const dates = [...new Set(matches.map((match) => match.fecha))];
  const initialDate = latestDateWithResults(matches) ?? latestDate(matches);
  const controls = createElement("div", "fixture-controls");
  const label = createElement("label", "", "Filtrar por fecha");
  label.htmlFor = "fixture-date-filter";

  const select = createElement("select");
  select.id = "fixture-date-filter";
  select.dataset.fixtureFilter = "";
  select.setAttribute("aria-label", "Filtrar partidos por fecha");
  const allOption = createElement("option", "", "Todas las fechas");
  allOption.value = "todas";
  select.append(allOption);

  for (const date of dates) {
    const option = createElement("option", "", `FECHA ${String(date).padStart(2, "0")}`);
    option.value = String(date);
    select.append(option);
  }
  const dateToSelect = selectedDate ?? (initialDate === null ? "todas" : String(initialDate));
  select.value = dates.some((date) => String(date) === dateToSelect) ? dateToSelect : "todas";
  controls.append(label, select);

  const visibleMatches =
    select.value === "todas"
      ? matches
      : matches.filter((match) => String(match.fecha) === select.value);
  const rounds = new Map();
  for (const match of visibleMatches) {
    if (!rounds.has(match.fecha)) rounds.set(match.fecha, []);
    rounds.get(match.fecha).push(match);
  }

  const content = document.createDocumentFragment();
  content.append(controls);
  for (const [date, roundMatches] of rounds) {
    const round = createElement("section", "fixture-round");
    const heading = createElement(
      "h3",
      "fixture-round-title",
      `FECHA ${String(date).padStart(2, "0")}`,
    );
    round.append(heading);
    for (const match of roundMatches) round.append(renderMatch(match));
    content.append(round);
  }

  if (rounds.size === 0) {
    content.append(createElement("p", "empty-state", "No hay partidos para mostrar."));
  }
  container.replaceChildren(content);
}