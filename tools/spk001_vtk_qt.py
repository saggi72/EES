"""SPK-001 spike: PyQt6 + VTK integration (offscreen).

Tests whether VTK can render inside a Qt window in the same process.
OCC part of SPK-001 is NOT_VERIFIED: cadquery-ocp wheel blocked by proxy.

Run: .venv\\Scripts\\python.exe tools\\spk001_vtk_qt.py
"""

from __future__ import annotations

import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import vtk  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402
from vtkmodules.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor  # noqa: E402


def main() -> int:
    """Render a cone in a Qt widget and save a screenshot."""
    app = QApplication(sys.argv)
    widget = QVTKRenderWindowInteractor()
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.1, 0.1, 0.15)
    widget.GetRenderWindow().AddRenderer(renderer)

    cone = vtk.vtkConeSource()
    cone.SetResolution(32)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(cone.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    renderer.AddActor(actor)
    renderer.ResetCamera()

    widget.resize(640, 480)
    widget.show()
    app.processEvents()

    start = time.perf_counter()
    widget.GetRenderWindow().Render()
    render_ms = (time.perf_counter() - start) * 1000
    app.processEvents()

    window_to_image = vtk.vtkWindowToImageFilter()
    window_to_image.SetInput(widget.GetRenderWindow())
    window_to_image.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName("docs/reports/spk001-vtk-qt.png")
    writer.SetInputConnection(window_to_image.GetOutputPort())
    writer.Write()
    saved = True
    image_size = window_to_image.GetOutput().GetDimensions()
    print(f"vtk_version={vtk.vtkVersion.GetVTKVersion()}")
    print(f"render_ms={render_ms:.1f}")
    print(f"screenshot_saved={saved}")
    print(f"image_size={image_size[0]}x{image_size[1]}")
    widget.close()
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main())
