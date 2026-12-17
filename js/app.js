import { loadTournamentData } from "./data-loader.js";
import { renderHome } from "./render-home.js";
import { renderFixture } from "./render-fixture.js";
import { renderStandings } from "./render-posiciones.js";
import { renderInstitutional, renderTeams } from "./render-equipos.js";

const fixtureContainer = document.getElementById("fixture-list");

if (fixtureContainer) {
  let fixtureData = [];
  fixtureContainer.addEventListener("change", (event) => {
    const target = event.target;
    if (target instanceof HTMLSelectElement && target.matches("[data-fixture-filter]")) {
      renderFixture(fixtureContainer, fixtureData, target.value);
    }
  });

  try {
    const data = await loadTournamentData();
    fixtureData = data.fixture;
    renderHome(data);
    renderFixture(fixtureContainer, fixtureData);
    renderStandings(data.tablasPosiciones);
    renderTeams(data.equipos);
    renderInstitutional(data.institucional, data.equipos);
  } catch (error) {
    const errorElement = document.getElementById("load-error");
    if (errorElement) {
      const message = error instanceof Error ? error.message : "Error desconocido.";
      errorElement.textContent = `No se pudo cargar el torneo. ${message}`;
      errorElement.hidden = false;
    }
  }
}