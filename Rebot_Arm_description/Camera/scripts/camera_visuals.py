"""Visual-only wrist camera parts. Dimensions in mm, looking at the front (+Z).

Keep vendor meshes, joints and contact surfaces intact. Group the details by
finish so the number of draw calls is independent of the number of screws,
lens elements and surface-mount components.
"""
from collections import defaultdict
import xml.etree.ElementTree as ET

import numpy as np

from mesh_pack import STL, binary_stl


# Display RGB, MuJoCo specular and shininess. The browser converts RGB to linear.
FINISHES = {
    "mount_black": ((.15, .155, .165), .18, .34),
    "fastener": ((.53, .55, .57), .65, .52),
    "drive": ((.085, .09, .1), .15, .36),
    "silver": ((.78, .80, .82), .48, .36),
    "graphite": ((.26, .27, .30), .38, .44),
    "mask": ((.050, .054, .066), .22, .78),
    "barrel": ((.13, .14, .16), .26, .47),
    "trim": ((.32, .35, .38), .55, .48),
    "glass": ((.09, .20, .28), .85, .72),
    "pupil": ((.018, .026, .041), .32, .75),
    "projector": ((.19, .34, .30), .64, .62),
    "board": ((.10, .105, .12), .17, .38),
    "gold": ((.77, .55, .36), .47, .51),
    "ceramic": ((.83, .81, .72), .15, .4),
}


def loft(sections):
    """Connect counterclockwise contours, including the closing section."""
    rings = np.asarray(sections)
    a = rings
    b = np.roll(a, -1, axis=1)
    c = np.roll(b, -1, axis=0)
    d = np.roll(a, -1, axis=0)
    return np.stack([a, b, c, a, c, d], axis=2).reshape(-1, 3, 3)


def missing_chamfer(path):
    """Bridge the two exposed rim loops in a vendor bracket, in original STL coordinates."""
    triangles = np.fromfile(path, dtype=STL, offset=84)["points"]
    vertices, faces = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    faces = faces.reshape(-1, 3)
    edges = np.stack((faces, np.roll(faces, 1, axis=1)), axis=2).reshape(-1, 2)
    edges, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    rim = vertices[np.unique(edges[counts == 1])]
    if len(rim) == 0:
        return None

    # Both rear plates are inclined 30 degrees. Each STL omits one conical
    # surface, on opposite sides. Use the actual (unequally sampled) rings.
    s, c = .5, np.sqrt(.75)
    local = (rim - rim.mean(axis=0)) @ [[1, 0, 0], [0, c, -s], [0, s, c]]
    outer = local[:, 2] < 0
    np.testing.assert_allclose(np.linalg.norm(local[:, :2], axis=1),
                               np.where(outer, 3.9, 2.9), atol=.002)
    order = np.argsort(np.arctan2(local[:, 1], local[:, 0]))
    a, b = order[outer[order]][-1], order[~outer[order]][-1]
    strip = []
    for i in order:
        strip.append((a, b, i))
        if outer[i]:
            a = i
        else:
            b = i
    return rim[strip]


class Parts:
    def __init__(self):
        self.parts = defaultdict(list)

    def attach(self, link, directory, stem, xyz="0 0 0", rpy="0 0 0"):
        for kind, pieces in self.parts.items():
            path = directory / f"{stem}_{kind}.stl"
            path.write_bytes(binary_stl(np.concatenate(pieces), b"B601 wrist camera visual", drop_degenerate=True))
            visual = ET.SubElement(link, "visual")
            ET.SubElement(visual, "origin", xyz=xyz, rpy=rpy)
            ET.SubElement(ET.SubElement(visual, "geometry"), "mesh",
                          filename=f"../meshes/details/{path.name}", scale="0.001 0.001 0.001")
            finish(visual, kind)

    def screw(self, center, style, angle, *, rear=False, tilt=0):
        """Visible head and captive shank. Local +Z points out of the bore."""
        t = np.arange(48) * (2 * np.pi / 48)
        if style == "socket":
            # 2.5 mm across flats, slight entry chamfer, 5.5 mm M3 cap.
            recess = 1.25 / np.cos(t % (np.pi / 3) - np.pi / 6)
            profile = [(0, -5.9), (1.47, -5.9), (1.47, -3), (2.62, -3),
                       (2.74, -2.87), (2.74, -.25), (2.54, -.05),
                       (recess + .12, -.05), (recess, -.17)]
            floor, scale = -1.14, .98
        else:
            # Intersect the two perpendicular slots with radial rays.
            a, b = np.sort(np.abs([np.cos(t), np.sin(t)]), axis=0)
            recess = np.minimum(.63 / b, .145 / np.maximum(a, 1e-6))
            if style == "countersunk":  # KA3, 90 degree seat
                profile = [(0, -2.78), (1.45, -2.78), (1.45, -1.70), (2.98, -.17),
                           (2.98, -.10), (2.88, -.035)]
                floor, scale = -1.15, .63
            else:  # M2 pan head on the camera PCB
                profile = [(0, -1.6), (.93, -1.6), (.93, 0), (1.72, 0),
                           (1.83, .12), (1.8, .69), (1.67, .9), (1.34, 1.04)]
                floor, scale = .35, .61
            radius, top = profile[-1]
            recess *= radius
            profile.extend([(recess * 1.08, top), (recess, top - .08)])
        t += np.deg2rad(angle)
        u, v = np.cos(t), np.sin(t)
        flip = -1 if rear else 1
        s, c = np.sin(np.deg2rad(tilt)), np.cos(np.deg2rad(tilt))

        def ring(r, z):
            xyz = np.column_stack((u * r, v * r * flip, np.full(len(t), z * flip)))
            return (xyz + center) @ [[1, 0, 0], [0, c, s], [0, -s, c]]

        profile.extend([(recess * scale, floor), (0, floor)])
        self.parts["fastener"].append(loft([ring(r, z) for r, z in profile]))
        # A dark, thin floor inside the drive models occlusion in both viewers.
        self.parts["drive"].append(loft([ring(0, floor), ring(recess * scale, floor),
                                         ring(recess * scale, floor + .012), ring(0, floor + .012)]))

    def bracket(self, model):
        # Countersink centers in each bundled mount STL's own coordinate frame.
        x, y, front, back = {
            "uvc32": (0, 0, 14.2, -13.7),
            "d405": (-.00131, -20.46947, 40.58354, 14.58354),
            "d435i": (-.01493, -14.71714, 39.22369, 13.22369),
        }[model]
        for dx in (-11, 11):
            self.screw((x + dx, y, front), "countersunk", 25 + dx)
            self.screw((x + dx, y, back), "countersunk", 47 - dx, rear=True)
        # The rear M3 seats lie on the inclined camera plate. The UVC module
        # instead fastens from the front through its four corner holes.
        seats = {
            "uvc32": (),
            "d405": ((-9.99854, 54.91214, -40.2315), (10.00146, 54.91214, -40.2315)),
            "d435i": ((-22.49842, 46.54199, -47.055), (22.41671, 46.39355, -47.055)),
        }[model]
        for center in seats:
            self.screw(center, "socket", 27 + center[0], rear=True, tilt=30)

    def turn(self, finish, x, y, profile, n=48):
        # Closed radial profile (radius, height), traversed from base to rim.
        angles = np.arange(n) * (2 * np.pi / n)
        unit = np.column_stack((np.cos(angles), np.sin(angles), np.zeros(n)))
        rings = [unit * radius + (x, y, z) for radius, z in profile]
        self.parts[finish].append(loft(rings))

    def disc(self, finish, x, y, r, bottom, top, n=48):
        self.turn(finish, x, y, [(0, bottom), (r, bottom), (r, top), (0, top)], n)

    def plate(self, finish, x, y, w, h, bottom, top, r=0, bevel=0):
        corners = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)])
        xy = corners * (w / 2 - r, h / 2 - r)
        if r:
            angle = (np.arange(4)[:, None] + np.linspace(0, 1, 17)) * (np.pi / 2)
            arc = np.stack((np.cos(angle), np.sin(angle)), axis=2)
            xy = (xy[:, None, :] + r * arc).reshape(-1, 2)
        edge = xy
        if bevel:
            edge = xy - bevel * arc.reshape(-1, 2)

        def layer(points, z):
            return np.column_stack((points + (x, y), np.full(len(xy), z)))

        rings = [layer(np.zeros_like(xy), bottom), layer(xy, bottom)]
        if bevel:
            rings.append(layer(xy, top - bevel))
        rings.extend([layer(edge, top), layer(np.zeros_like(xy), top)])
        self.parts[finish].append(loft(rings))

    def optic(self, x, r, z, coating="glass"):
        """Black baffle, machined retaining lip, crown and central aperture."""
        def surface(material, profile):
            self.turn(material, x, 0, [(a * r, z + b) for a, b in profile])

        surface("barrel", [(0, -.15), (1, -.15), (1, .035), (.95, .10),
                           (.86, .10), (.79, .045), (.74, .115), (.67, .115),
                           (.62, .06), (0, .06)])
        surface("trim", [(.79, .045), (.83, .08), (.81, .12), (.78, .105)])
        surface("pupil", [(0, .04), (.66, .04), (.63, .14), (.54, .14),
                          (.51, .095), (0, .095)])
        surface(coating, [(0, .07), (.525, .07), (.525, .115), (.47, .2),
                          (.39, .26), (.28, .31), (.16, .34), (0, .35)])
        if coating != "projector":
            self.disc("pupil", x, 0, .26 * r, z + .29, z + .365)

    def uvc(self):
        """ET-S231 V1.0, after removal of the 38 mm panel's breakaway rails."""
        for x in (-14, 14):
            for y in (-14, 14):
                self.turn("gold", x, y, [(1.1, 1.6), (1.93, 1.6),
                                         (1.93, 1.64), (1.1, 1.64)], 32)
                self.screw((x, y, 1.64), "pan", x + y * .7)

        # Square M12 holder and two side bosses on the 20 mm hole pattern.
        self.plate("barrel", 0, 0, 16.8, 16.8, 1.6, 5.17, .52, .18)
        for side in (-1, 1):
            x = side * 10
            self.plate("barrel", side * 8.59, 0, .75, 4.1, 1.6, 5.15)
            self.turn("barrel", x, 0, [(0, 1.6), (2.24, 1.6), (2.24, 4.98),
                                       (2.06, 5.17), (1.0, 5.17), (.84, 5.01),
                                       (.84, 4.1), (0, 4.1)], 32)
            self.disc("drive", x, 0, .83, 4.08, 4.19, 32)
            self.disc("trim", x, 0, .48, 4.16, 4.36, 24)
            self.screw((x, 0, 0), "pan", 22 + x, rear=True)

        # The vendor drawing specifies the M12x0.5 thread but omits the
        # removable optics. Approximate the 120-degree assembly without its
        # shipping cap. Keep all surfaces inside the RGB camera's near clip.
        self.turn("barrel", 0, 0, [(3.8, 5), (7.75, 5), (7.35, 5.56), (7.2, 9.68),
                                   (7.04, 9.86), (6.68, 9.86), (6.68, 10.3),
                                   (7.96, 10.3), (8.21, 10.53), (8.21, 11.05),
                                   (8.04, 11.15), (8.04, 13.69), (8.33, 13.94),
                                   (8.33, 14.74), (8.06, 15.05), (7.36, 15.05),
                                   (7.15, 14.81), (7.15, 14.42), (0, 14.42),
                                   (0, 9.93), (3.8, 9.93)], 96)
        # Straight fluting catches light along the focus ring's edges.
        t = np.arange(192) * np.pi / 96
        radius = np.where(np.arange(len(t)) % 2, 8.28, 8.07)
        self.parts["barrel"].append(loft([
            np.column_stack((np.cos(t) * r, np.sin(t) * r, np.full(len(t), z)))
            for r, z in [(8, 11.1), (radius, 11.28), (radius, 13.61), (8, 13.8)]
        ]))
        self.turn("trim", 0, 0, [(7.86, 15), (8.06, 15), (7.98, 15.08), (7.87, 15.08)], 96)
        self.turn("pupil", 0, 0, [(0, 14.36), (7.18, 14.36), (7.18, 14.66),
                                  (6.97, 14.84), (6.32, 14.84), (6.16, 14.61), (0, 14.61)], 96)
        self.turn("glass", 0, 0, [(0, 14.52), (6.28, 14.52), (6.17, 14.69),
                                  (5.58, 14.89), (4.76, 15.09), (3.64, 15.31),
                                  (2.53, 15.46), (1.22, 15.56), (0, 15.59)], 96)
        self.turn("pupil", 0, 0, [(0, 15.42), (2.41, 15.42), (2.4, 15.49),
                                  (1.15, 15.59), (0, 15.62)], 64)
        self.pcb_components()

    def pcb_components(self):
        # Paired round and square test pads on the outside edges.
        for side in (-1, 1):
            for y in (-9.9, -.65, 8.56):
                x = side * 14.65
                self.plate("gold", x, y - .92, 1.22, 1.22, 1.6, 1.64)
                self.disc("gold", x, y + .92, .6, 1.6, 1.64, 20)
                self.disc("trim", x, y + .92, .32, 1.63, 1.66, 16)
            for y in ((14.55,) if side < 0 else (-14.55, 14.55)):
                self.plate("gold", side * 7.24, y, 1.1, 1.3, 1.6, 1.64)
                self.disc("gold", side * 8.86, y, .61, 1.6, 1.64, 20)

        # Small asymmetric SMD groups outside the footprint of the holder.
        for x, y in [(-11.32, 10.94), (-9.4, 10.94), (-11.48, 8.42), (-11.48, 6.95),
                     (-11.48, 5.48), (-11.48, 4), (-3.36, 11.69), (-3.36, 13.41),
                     (-.23, 11.6), (2.31, 11.6), (11.26, 9.42), (-10.59, -8.16),
                     (-10.59, -9.88), (-6.45, -11.4), (10.89, -5.6), (12.3, -7.3),
                     (10.89, -8.8)]:
            self.plate("silver", x, y, 1.48, .77, 1.6, 1.9)
            self.plate("ceramic" if y < 0 else "barrel", x, y, .85, .8, 1.87, 2.05)

        # Rear, down-board 4-pin header (1.5 mm pitch). Leave the mating
        # connector open. The shell sits inside the 4 mm relief in the mount.
        x, y = -6.25, -14
        self.plate("ceramic", x, y, 7, 3.76, -.86, 0)
        for side in (-1, 1):
            self.plate("ceramic", x + side * 3.28, y, .44, 3.76, -3.95, -.8)
            self.plate("ceramic", x, y + side * 1.68, 6.2, .40, -3.95, -.8)
        for pin in range(4):
            px = x + (pin - 1.5) * 1.5
            self.plate("gold", px, y, .36, .38, -3.52, -.8)
            self.turn("fastener", px, y, [(0, 1.6), (.54, 1.6), (.52, 1.69),
                                           (.35, 1.85), (.19, 2.13), (0, 2.13)], 16)
        # Low-profile controller and passive components on the rear face.
        self.plate("barrel", 2.4, -8.6, 3.45, 5.65, -1.14, 0, .24)
        for i in range(10):
            for side in (-1, 1):
                self.plate("fastener", 2.4 + 1.8 * side, -8.6 + (i - 4.5) * .5, .7, .26, -.49, 0)
        for x, y in [(-2.5, -2), (-2.5, -4), (-2.5, -6), (-2.5, -8), (-2.5, -10),
                     (-5.3, -6), (-5.3, -8), (-5.3, -10), (1, -13), (4, -13), (5.7, -4)]:
            self.plate("silver", x, y, 1.4, .73, -.38, 0)
            self.plate("ceramic", x, y, .8, .76, -.45, -.34)


def finish(visual, kind):
    material = visual.find("material")
    if material is None:
        material = ET.SubElement(visual, "material")
    material.clear()
    material.set("name", "camera_" + kind)
    ET.SubElement(material, "color", rgba=" ".join(map(str, (*FINISHES[kind][0], 1))))
    if kind in ("mask", "glass", "projector", "board"):
        ET.SubElement(material, "texture", filename=f"../textures/{kind}.png")


def add_visuals(root, model, camera_dir):
    directory = camera_dir / "meshes/details"
    directory.mkdir(parents=True, exist_ok=True)
    mount = root.find("link[@name='camera_mount_link']")
    finish(mount.find("visual"), "mount_black")
    bracket = "d435i" if model == "gemini2" else model
    hardware = Parts()
    src = mount.find("visual/geometry/mesh").get("filename")
    chamfer = missing_chamfer(camera_dir / "urdf" / src)
    if chamfer is not None:
        hardware.parts["mount_black"].append(chamfer)
        hardware.attach(mount, directory, bracket)
        hardware = Parts()
    hardware.bracket(bracket)
    hardware.attach(mount, directory, f"{bracket}_mount")
    body = root.find("link[@name='camera_link']")
    front = Parts()
    # X points forward in the depth camera links. Place the panel relative to
    # the original housing centre and use the source optical baseline.
    rotation = "1.5707963267948966 0 1.5707963267948966"
    if model == "uvc32":
        # Local camera axes are right/down as seen from behind the PCB.
        rotation, origin = "0 0 3.141592653589793", "0 0 0"
        for visual, kind in zip(body.findall("visual"), ("board", "barrel", "barrel")):
            finish(visual, kind)
        front.uvc()
    else:
        finish(body.find("visual"), "graphite" if model == "gemini2" else "silver")
        if model == "d405":
            origin = "0.0038 -0.009 0"
            front.plate("mask", 0, 0, 39.78, 39.78, -.55, .025, 6.89, .16)
            for x in (-9, 9):
                front.optic(x, 4.95, .025)
        elif model == "d435i":
            origin = "0.0043 -0.0175 0"
            front.plate("mask", 0, 0, 81.82, 16.82, -.73, .035, 8.41, .16)
            for x in (-32.5, 17.5):
                front.optic(x, 4.75, .035)
            front.optic(-7.5, 5.72, .035, "projector")
            front.optic(32.5, 3.83, .035)
        else:
            # Upstream repeats the RGB optic on two frames. The unrotated
            # copy protrudes through the window. Keep the optical-frame copy.
            rgb = root.find("link[@name='camera_color_frame']")
            rgb.remove(rgb.find("visual"))
            origin = "0.00519 -0.025 0"
            front.plate("mask", 0, 0, 83.65, 19.15, -1.15, -.48, 9.575, .16)
            for x in (-25, 25):
                front.optic(x, 6.88, -.48)
            front.optic(10.995, 4.42, -.48)
            front.optic(0, 3.47, -.48, "projector")
            front.disc("trim", -8.6, 0, 1.08, -.5, -.39)
            front.disc("silver", -8.6, 0, .61, -.4, -.33)

    front.attach(body, directory, model, origin, rotation)
