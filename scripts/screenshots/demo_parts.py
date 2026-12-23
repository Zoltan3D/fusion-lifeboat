"""Draws the previews of the made-up designs of demo_state.py: small CAD models, rendered like
Fusion's own thumbnails. Nothing here comes from a real account.

    python scripts/screenshots/demo_parts.py OUT_DIR   (needs: pip install cadquery)"""

import math
import os
import sys

import cadquery as cq
import vtk

GREY, DARK, ORANGE = (0.66, 0.68, 0.71), (0.27, 0.29, 0.32), (0.93, 0.49, 0.16)
BLUE, GREEN, WOOD = (0.25, 0.47, 0.76), (0.13, 0.45, 0.30), (0.79, 0.62, 0.42)
SIZE = 512


def box(x, y, z, at=(0, 0, 0), fillet=0):
    b = cq.Workplane("XY").box(x, y, z)
    if fillet:
        b = b.edges("|Z").fillet(fillet)
    return b.translate(at)


def cyl(r, h, at=(0, 0, 0), hole=0):
    c = cq.Workplane("XY").circle(r)
    if hole:
        c = c.circle(hole)
    return c.extrude(h).translate(at)


def frame_250():
    parts = [(box(60, 34, 3, fillet=6), DARK), (box(48, 28, 2, (0, 0, 22), 5), DARK)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.degrees(math.atan2(sy, sx * 1.1))
            arm = box(78, 10, 4).translate((39, 0, 3)).rotate((0, 0, 0), (0, 0, 1), a)
            x, y = 78 * math.cos(math.radians(a)), 78 * math.sin(math.radians(a))
            parts += [(arm, DARK), (cyl(10, 10, (x, y, 4)), GREY), (cyl(3, 16, (x, y, 4)), ORANGE)]
            parts.append((cyl(2, 20, (sx * 18, sy * 10, 1)), ORANGE))
    return parts


def arm():
    a = box(90, 16, 5, fillet=7.9).union(cyl(15, 5, (45, 0, -2.5)))
    for x in (-36, -26):
        a = a.cut(cyl(2, 20, (x, 0, -10)))
    a = a.cut(cyl(5, 20, (45, 0, -10))).cut(box(34, 6, 20, (4, 0, 0), 2.9))
    for k in range(4):
        r = math.radians(45 + 90 * k)
        a = a.cut(cyl(1.6, 20, (45 + 10 * math.cos(r), 10 * math.sin(r), -10)))
    return [(a, DARK)]


def camera_mount():
    base = box(50, 40, 4, fillet=5)
    for x in (-20, 20):
        for y in (-15, 15):
            base = base.cut(cyl(2, 20, (x, y, -10)))
    side = box(4, 30, 30, (0, 0, 17)).edges(">Z and |X").fillet(10)
    side = side.cut(cq.Workplane("YZ").center(0, 20).circle(3).extrude(20, both=True))
    return [
        (base, ORANGE),
        (side.translate((-15, 0, 0)), ORANGE),
        (side.translate((15, 0, 0)), ORANGE),
    ]


def gps_mast():
    return [(cyl(16, 4), DARK), (cyl(4, 60, (0, 0, 4)), GREY), (cyl(22, 4, (0, 0, 64)), DARK),
            (box(26, 26, 8, (0, 0, 72), 4), BLUE)]  # fmt: skip


def battery_strap():
    ring = box(70, 26, 34).edges("|Y").fillet(8).cut(box(64, 40, 28).edges("|Y").fillet(5))
    return [(ring, DARK), (box(24, 30, 6, (0, 0, 19)).edges("|Z").fillet(3), ORANGE)]


def router_jig():
    p = (
        box(100, 70, 8, fillet=6)
        .cut(box(56, 14, 20, (0, 8, 0), 6.9))
        .cut(cyl(9, 20, (0, -20, -10)))
    )
    return [(p, WOOD), (box(100, 6, 14, (0, 38, 3)), BLUE)]


def clamp():
    c = box(16, 14, 70).union(box(60, 14, 14, (22, 0, 28))).union(box(60, 14, 14, (22, 0, -28)))
    return [(c.edges("|Y").fillet(3), BLUE), (cyl(4, 46, (42, 0, -52)), GREY),
            (cyl(9, 5, (42, 0, -8)), DARK), (box(30, 5, 5, (42, 0, -50)), DARK)]  # fmt: skip


def saw_fence():
    f = box(120, 14, 34).cut(box(130, 8, 12, (0, 0, 10))).cut(box(130, 8, 8, (0, 0, -9)))
    return [
        (f, GREY),
        (box(16, 46, 6, (-46, 14, -20)), ORANGE),
        (box(16, 46, 6, (46, 14, -20)), ORANGE),
    ]


def wall_panel():
    p = box(8, 110, 80)
    for y in range(-45, 46, 15):
        for z in range(-30, 31, 15):
            p = p.cut(cq.Workplane("YZ").center(y, z).circle(2.6).extrude(20, both=True))
    return [(p, WOOD), (box(26, 4, 4, (-15, -15, 15)), DARK), (box(26, 4, 4, (-15, 15, 15)), DARK),
            (box(22, 40, 5, (-15, 0, -18)), ORANGE)]  # fmt: skip


def hotend_fan_duct():
    d = cq.Workplane("XY").rect(44, 44).workplane(offset=34).rect(18, 12).loft()
    d = d.cut(cq.Workplane("XY").circle(18).workplane(offset=34).rect(14, 8).loft())
    return [(d, ORANGE), (box(48, 48, 5, (0, 0, -2.5), 4).cut(cyl(18, 20, (0, 0, -10))), DARK)]


def spool_holder():
    spool = cyl(38, 5, hole=10).union(cyl(38, 5, (0, 0, 33), 10)).union(cyl(16, 34, hole=10))
    wound = cyl(30, 28, (0, 0, 5), 16)
    turn = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 19, 0))  # noqa: E731
    return [(turn(spool), DARK), (turn(wound), ORANGE), (box(30, 60, 6, (0, 0, -50)), GREY),
            (box(8, 5, 50, (0, 27, -26)), GREY), (box(8, 5, 50, (0, -27, -26)), GREY)]  # fmt: skip


def controller_board():
    parts = [(box(90, 60, 2, fillet=3), GREEN), (box(18, 18, 3, (0, 4, 2.5)), DARK)]
    parts += [(box(10, 14, 9, (-38, y, 5)), BLUE) for y in (-18, 0, 18)]
    parts += [(box(9, 9, 5, (x, -20, 3.5)), GREY) for x in (-14, 2, 18, 34)]
    parts += [(cyl(4, 9, (36, y, 1)), DARK) for y in (6, 18)]
    return parts


def enclosure():
    b = box(100, 70, 34, fillet=6).cut(box(92, 62, 34, (0, 0, 4), 3))
    for x in range(-30, 31, 10):
        b = b.cut(box(4, 20, 18, (x, -34, 0)))
    return [(b, GREY), (box(70, 44, 2, (0, 0, -8), 2), GREEN)]


def planter():
    p = cq.Workplane("XY").polygon(8, 60).workplane(offset=56).polygon(8, 92).loft()
    p = p.cut(
        cq.Workplane("XY")
        .workplane(offset=6)
        .polygon(8, 54)
        .workplane(offset=52)
        .polygon(8, 84)
        .loft()
    )
    return [(p, ORANGE), (cyl(38, 3), DARK)]


def hose_reel():
    turn = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)  # noqa: E731
    disc = cyl(40, 4, hole=8)
    for k in range(5):
        a = math.radians(72 * k)
        disc = disc.cut(cyl(8, 20, (24 * math.cos(a), 24 * math.sin(a), -5)))
    return [(turn(disc).translate((0, 24, 0)), GREY), (turn(disc).translate((0, -20, 0)), GREY),
            (turn(cyl(26, 40, hole=8)).translate((0, 20, 0)), GREEN), (box(70, 60, 5, (0, 0, -44)), DARK),  # noqa: E501
            (turn(cyl(3, 24)).translate((28, -24, 14)), ORANGE)]  # fmt: skip


def bird_house():
    body = (cq.Workplane("XZ").polyline([(-25, 0), (25, 0), (25, 45), (0, 68), (-25, 45)]).close()
            .extrude(22, both=True))  # fmt: skip
    body = body.cut(cq.Workplane("XZ").center(0, 34).circle(9).extrude(60, both=True))
    roof = box(44, 56, 4).rotate((0, 0, 0), (0, 1, 0), 42.6)
    left = box(44, 56, 4).rotate((0, 0, 0), (0, 1, 0), -42.6)
    return [(body, WOOD), (roof.translate((16, 0, 56)), ORANGE), (left.translate((-16, 0, 56)), ORANGE),  # noqa: E501
            (cq.Workplane("XZ").center(0, 18).circle(2.5).extrude(34), DARK)]  # fmt: skip


PARTS = {
    "Frame 250": frame_250, "Arm": arm, "Camera mount": camera_mount, "GPS mast": gps_mast,
    "Battery strap": battery_strap, "Router jig": router_jig, "Clamp": clamp,
    "Saw fence": saw_fence, "Wall panel": wall_panel, "Hotend fan duct": hotend_fan_duct,
    "Spool holder": spool_holder, "Controller board": controller_board, "Enclosure": enclosure,
    "Planter": planter, "Hose reel": hose_reel, "Bird house": bird_house,
}  # fmt: skip


def render(parts, path):
    ren = vtk.vtkRenderer()
    ren.SetBackground(0.955, 0.96, 0.965)
    for solid, color in parts:
        shape = solid.val() if isinstance(solid, cq.Workplane) else solid
        points, triangles = shape.tessellate(0.15, 0.15)
        pts, cells = vtk.vtkPoints(), vtk.vtkCellArray()
        for p in points:
            pts.InsertNextPoint(p.x, p.y, p.z)
        for tri in triangles:
            cells.InsertNextCell(3, tri)
        mesh = vtk.vtkPolyData()
        mesh.SetPoints(pts)
        mesh.SetPolys(cells)
        clean = vtk.vtkCleanPolyData()
        clean.SetInputData(mesh)
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputConnection(clean.GetOutputPort())
        normals.SetFeatureAngle(30)
        edges = vtk.vtkFeatureEdges()
        edges.SetInputConnection(clean.GetOutputPort())
        edges.SetFeatureAngle(30)
        edges.ColoringOff()
        for source, is_edge in ((normals, False), (edges, True)):
            mapper = vtk.vtkPolyDataMapper()
            mapper.SetInputConnection(source.GetOutputPort())
            mapper.ScalarVisibilityOff()
            actor = vtk.vtkActor()
            actor.SetMapper(mapper)
            prop = actor.GetProperty()
            if is_edge:
                prop.SetColor(0.08, 0.09, 0.1)
                prop.SetLineWidth(1.8)
                mapper.SetResolveCoincidentTopologyToPolygonOffset()
                mapper.SetRelativeCoincidentTopologyLineOffsetParameters(-2, -2)
            else:
                prop.SetColor(*color)
                prop.SetAmbient(0.32)
                prop.SetDiffuse(0.72)
                prop.SetSpecular(0.15)
            ren.AddActor(actor)
    cam = ren.GetActiveCamera()
    cam.SetPosition(-0.75, -1.25, 0.85)
    cam.SetFocalPoint(0, 0, 0)
    cam.SetViewUp(0, 0, 1)
    ren.ResetCamera()
    cam.Zoom(1.02)
    ren.ResetCameraClippingRange()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(8)
    win.SetSize(SIZE, SIZE)
    win.AddRenderer(ren)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.ReadFrontBufferOff()
    out = vtk.vtkPNGWriter()
    out.SetFileName(path)
    out.SetInputConnection(grab.GetOutputPort())
    out.Write()


def main(out):
    os.makedirs(out, exist_ok=True)
    for name, build in PARTS.items():
        render(build(), os.path.join(out, name + ".png"))
        print(name)


if __name__ == "__main__":
    main(sys.argv[1])
