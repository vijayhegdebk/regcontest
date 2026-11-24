"""Diagram figures for the Phase-2 PES report: two-plane architecture,
Level-0/Level-1 data flow diagrams, and a use case diagram.

The diagrams are authored as PlantUML sources in diagrams/*.puml (shared
style in diagrams/style.iuml) and rendered with the PlantUML jar using the
portable Graphviz at D:\\tmp\\graphviz (falling back to bundled Smetana).
DFDs follow Gane-Sarson notation: rectangles are external entities, rounded
rectangles are numbered processes, cylinders are data stores; every diagram
carries a legend. All four report builders call make_all(), which renders
only sources newer than their PNGs, into the same pes_fig3*.png filenames
the builders already reference.

Requirements (same convention as the portable TinyTeX on D:):
  * Java  - looked up at JAVA_CANDIDATES, then on PATH
  * PlantUML jar at D:\\tmp\\plantuml\\plantuml.jar
    (https://github.com/plantuml/plantuml/releases/latest/download/plantuml.jar)
"""

import os
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "diagrams")
JAR = r"D:\tmp\plantuml\plantuml.jar"
GRAPHVIZ_DOT = r"D:\tmp\graphviz\Graphviz-12.2.1-win64\bin\dot.exe"
JAVA_CANDIDATES = [
    r"C:\Program Files\Java\jdk-17\bin\java.exe",
]

NAMES = {
    "architecture": "pes_fig31_architecture",
    "dfd0": "pes_fig32_dfd0",
    "dfd1": "pes_fig33_dfd1_decision",
    "dfd2": "pes_fig34_dfd1_contest",
    "usecase": "pes_fig35_usecase",
}


def _java():
    for cand in JAVA_CANDIDATES:
        if os.path.exists(cand):
            return cand
    found = shutil.which("java")
    if found:
        return found
    raise SystemExit("java not found - it is required to render the report "
                     "diagrams with PlantUML (see diagrams.py header)")


def make_all(figdir):
    """Render every diagram into figdir; returns {key: png path}.

    The diagrams are authored in svgdiagrams.py (hand-laid SVG in the approved
    reference design) and rendered by headless Chrome/Edge. The PlantUML
    sources under diagrams/ are kept as an earlier generation for reference.
    """
    import svgdiagrams
    return svgdiagrams.make_all(figdir)


if __name__ == "__main__":
    for k, p in make_all(os.path.join(HERE, "figures")).items():
        print(k, "->", p)
