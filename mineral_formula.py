from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# Molmassen in g/mol für häufige Oxide
molar_masses: Dict[str, float] = {
    "SiO2": 60.0843,
    "Al2O3": 101.9613,
    "FeO": 71.844,
    "Fe2O3": 159.688,
    "MnO": 70.9374,
    "MgO": 40.3044,
    "CaO": 56.0774,
    "Na2O": 61.979,
    "K2O": 94.196,
    "TiO2": 79.866,
    "Cr2O3": 151.990,
    "NiO": 74.692,
    "CoO": 74.932,
    "ZnO": 81.379,
    "PbO": 223.2,
    "SO3": 80.0632,
    "P2O5": 141.9445,
    "H2O": 18.01528,
    "CO2": 44.0095,
    "CuO": 79.545,
    "Cu2O": 143.09,
}

# Zuordnung von Oxiden zu ihren Elementen und stöchiometrischen Koeffizienten
elements_per_oxide: Dict[str, Dict[str, int]] = {
    "SiO2": {"Si": 1, "O": 2},
    "Al2O3": {"Al": 2, "O": 3},
    "FeO": {"Fe": 1, "O": 1},
    "Fe2O3": {"Fe": 2, "O": 3},
    "MnO": {"Mn": 1, "O": 1},
    "MgO": {"Mg": 1, "O": 1},
    "CaO": {"Ca": 1, "O": 1},
    "Na2O": {"Na": 2, "O": 1},
    "K2O": {"K": 2, "O": 1},
    "TiO2": {"Ti": 1, "O": 2},
    "Cr2O3": {"Cr": 2, "O": 3},
    "NiO": {"Ni": 1, "O": 1},
    "CoO": {"Co": 1, "O": 1},
    "ZnO": {"Zn": 1, "O": 1},
    "PbO": {"Pb": 1, "O": 1},
    "SO3": {"S": 1, "O": 3},
    "P2O5": {"P": 2, "O": 5},
    "H2O": {"H": 2, "O": 1},
    "CO2": {"C": 1, "O": 2},
    "CuO": {"Cu": 1, "O": 1},
    "Cu2O": {"Cu": 2, "O": 1},
}

# Reihenfolge der Elemente für die Ausgabe
element_order: Dict[str, int] = {
    "Si": 1,
    "Al": 2,
    "Mg": 3,
    "Fe": 4,
    "Mn": 5,
    "Ca": 6,
    "Na": 7,
    "K": 8,
    "Ti": 9,
    "Cr": 10,
    "Ni": 11,
    "Co": 12,
    "Zn": 13,
    "Pb": 14,
    "S": 15,
    "P": 16,
    "H": 17,
    "C": 18,
    "Cu": 19,
}

# Standard-Basis-Sauerstoff für bekannte Mineralgruppen
basis_oxygen_map: Dict[str, int] = {
    "Olivin": 4,
    "Pyroxen": 6,
    "Granat": 12,
    "Amphibol": 22,
    "Glimmer": 22,
    "Feldspat": 8,
    "Spinell": 4,
    "Epidot": 12,
    "Allgemein": 3,
}


def find_data_file(filename: str, search_dirs: Optional[Sequence[Path]] = None) -> Optional[Path]:
    """Sucht eine Datei in den angegebenen Verzeichnissen."""
    if search_dirs is None:
        search_dirs = [Path.cwd(), Path(__file__).resolve().parent]

    for directory in search_dirs:
        try:
            path = Path(directory) / filename
            if path.exists():
                return path
        except Exception:
            continue
    return None


def _format_number(value: float) -> str:
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))
    return f"{value:.4f}".rstrip('0').rstrip('.')


def format_mineral_formula(cations: Dict[str, float], basis_oxygen: int, mineral_group: Optional[str] = None) -> str:
    """Erstellt einen Formel-String basierend auf den normalisierten Kationen und dem Sauerstoff-Basiswert."""
    # Sortiere nach definierter Elementreihenfolge, ansonsten alphabetisch
    sorted_elements = sorted(
        (e for e in cations if cations[e] and e != "O"),
        key=lambda x: element_order.get(x, 999)
    )

    parts = []
    for element in sorted_elements:
        value = cations[element]
        if value <= 0:
            continue
        parts.append(f"{element}{_format_number(value)}")

    parts.append(f"O{basis_oxygen}")
    return "".join(parts)


def calculate_mineral_formula(oxide_values: Dict[str, float], basis_oxygen: int, mineral_group: Optional[str] = None) -> Optional[Dict[str, object]]:
    """Berechnet Kationen aus Gewichtsprozent-Oxiden und normalisiert auf Basis-Sauerstoff."""
    if not oxide_values or basis_oxygen <= 0:
        return None

    cation_moles: Dict[str, float] = {}
    total_oxygen_moles = 0.0

    for oxide, wt_percent in oxide_values.items():
        if wt_percent is None or wt_percent <= 0:
            continue
        oxide = oxide.strip()
        if oxide not in molar_masses or oxide not in elements_per_oxide:
            continue

        molar_mass = molar_masses[oxide]
        oxide_moles = wt_percent / molar_mass
        composition = elements_per_oxide[oxide]

        for element, count in composition.items():
            if element == "O":
                total_oxygen_moles += oxide_moles * count
            else:
                cation_moles[element] = cation_moles.get(element, 0.0) + oxide_moles * count

    if total_oxygen_moles <= 0:
        return None

    normalization_factor = basis_oxygen / total_oxygen_moles
    normalized_cations = {element: amount * normalization_factor for element, amount in cation_moles.items()}
    total_cations = sum(normalized_cations.values())
    formula = format_mineral_formula(normalized_cations, basis_oxygen, mineral_group)

    return {
        "formula": formula,
        "cations": normalized_cations,
        "total_cations": total_cations,
        "normalization_factor": normalization_factor,
    }
