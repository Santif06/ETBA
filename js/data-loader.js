function isRecord(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function requireArray(value, name) {
  if (!Array.isArray(value)) {
    throw new Error(`Los datos del torneo no contienen una lista válida de ${name}.`);
  }

  return value;
}

export function normalizeTournamentData(data) {
  if (!isRecord(data)) {
    throw new Error("El archivo del torneo no contiene un objeto válido.");
  }

  const teams = requireArray(data.equipos, "equipos");
  const fixture = requireArray(data.fixture, "partidos");
  const tables = data.tablasPosiciones;

  if (!isRecord(tables)) {
    throw new Error("El archivo del torneo no contiene las tablas de posiciones.");
  }

  const institutional = data.institucional;
  if (!isRecord(institutional)) {
    throw new Error("El archivo del torneo no contiene los datos institucionales.");
  }

  return {
    equipos: teams,
    fixture,
    tablasPosiciones: {
      zonaA: requireArray(tables.zonaA, "la tabla de Zona A"),
      zonaB: requireArray(tables.zonaB, "la tabla de Zona B"),
      general: requireArray(tables.general, "la tabla general"),
    },
    institucional: institutional,
  };
}

export async function loadTournamentData() {
  let response;
  try {
    response = await fetch("./data/torneo.json");
  } catch {
    throw new Error("No se pudo conectar con los datos del torneo.");
  }

  if (!response.ok) {
    throw new Error(`No se pudieron cargar los datos del torneo (HTTP ${response.status}).`);
  }

  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("El archivo del torneo no contiene JSON válido.");
  }

  return normalizeTournamentData(data);
}