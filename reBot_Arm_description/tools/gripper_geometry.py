"""B601-RS gripper transmission and contact hulls, in the STEP assembly frame (mm)."""
import numpy as np

from contact_geometry import cut, slab


def clusters(values, gap):
    values = np.sort(values)
    return np.array([(group[0] + group[-1]) / 2
                     for group in np.split(values, np.flatnonzero(np.diff(values) > gap) + 1)])


def relieve_pinion(triangles):
    """Clear the rack corners on the shared 16-tooth visual profile (local X shaft, metres)."""
    points = triangles.reshape(-1, 3).copy()
    _, y, z = points.T
    radius = np.hypot(y, z)
    angle = np.arctan2(y, z)
    # Fold the tip angles into one pitch to find each flank after phasing.
    tips = radius > .00899
    phase = np.angle(np.mean(np.exp(16j * angle[tips]))) / 16
    side = np.sign((angle - phase + np.pi / 16) % (np.pi / 8) - np.pi / 16)
    # Allow for the exported rack corners and transient lag on reversal at
    # the RS arm's 2 ms step. Taper the 50 µm cut to zero at the root and tip.
    relief = np.interp(radius * 1000, [6.75, 7.15, 8.10, 8.75], [0, 1, 1, 0]) * 50e-6
    shift = np.divide(side * relief, radius, out=np.zeros_like(radius), where=radius > 0)
    c, s = np.cos(shift), np.sin(shift)
    points[:, 1], points[:, 2] = y * c - z * s, y * s + z * c
    return points.reshape(triangles.shape)


def transmission(parts, palm):
    """Measure tooth spacing on both racks. The exported gear is not phased to the racks."""
    gear, = (p for p in parts if p.name == "5-GEAR-1M16C")
    center = gear.center
    _, y, z = (np.concatenate(gear.solids).reshape(-1, 3) - center).T
    radius = np.hypot(y, z)
    tips = radius > radius.max() - .005
    # Split the angular samples in a valley, away from the tooth at +Y.
    angle = np.mod(np.arctan2(z[tips], y[tips]) + .15, 2 * np.pi) - .15
    teeth = clusters(angle, .1)
    period = 2 * np.pi / len(teeth)
    if len(teeth) != 16 or not np.allclose(np.diff(teeth), period, atol=.001):
        raise ValueError("Unexpected RS pinion tooth profile")
    racks = []
    for part in parts:
        if part.name != "2-RACK-1M":
            continue
        _, y, z = (np.concatenate(part.solids).reshape(-1, 3) - center).T
        # Mirror the lower rack onto the upper rack. Positive STEP X rotation
        # then moves both racks in their respective opening directions.
        tips = abs(y) < min(abs(y)) + .05
        positions = clusters(z[tips] * np.sign(y[tips]), 1.)[3:-3]  # skip end chamfers
        pitch = np.median(np.diff(positions))
        if not np.allclose(np.diff(positions), pitch, atol=.005):
            raise ValueError("Uneven rack pitch")
        racks.append((pitch, positions[np.argmin(abs(positions))]))
    if len(racks) != 2 or not np.allclose(*racks, atol=.005):
        raise ValueError("The two RS racks do not match")
    pitch, nearest = np.mean(racks, axis=0)
    # At zero travel the nearest rack tooth must face the middle of a gear valley.
    phase = (nearest / pitch - .5) * period - teeth[0]
    origin = (center * .001 - palm[:3, 3]) @ palm[:3, :3]
    return dict(teeth=len(teeth), pitch_mm=round(pitch, 6), axis=[-1, 0, 0],
                origin=origin.round(10).tolist(), phase_rad=round(phase, 9),
                rad_per_m=round(1000 * period / pitch, 9))


def finger_pieces(parts):
    clip, = (p for p in parts if p.name == "1-CLIP")
    shell = np.concatenate(clip.solids)
    pads = sorted((p for p in parts if p.name.startswith("6-SILICONE")), key=lambda p: p.center[0])
    start = shell[:, :, 0].min()
    for label, pad in zip(("front", "rear"), pads, strict=True):
        t = np.concatenate(pad.solids)
        x, y, z = t.transpose(2, 0, 1)
        # Split around each pad pocket so a whole-shell hull cannot bridge it.
        yield label + "_lip", clip, slab(shell, 0, start, x.min())
        pocket = slab(shell, 0, x.min(), x.max())
        sign = np.sign(pad.center[2])
        backing = slab(pocket, 1, y.min(), y.max())
        yield label + "_back", clip, cut(backing, 2, sign * abs(z).max(), sign)
        yield label + "_lower", clip, cut(pocket, 1, y.min(), -1)
        yield label + "_upper", clip, cut(pocket, 1, y.max(), 1)
        # Keep the silicone preload in the visuals. Rigid pads meet at the midplane.
        t[:, :, 2] = sign * np.maximum(0, sign * z)
        yield label + "_pad", pad, t
        start = x.max()
    yield "heel", clip, cut(shell, 0, start, 1)
    for part in parts:
        t = np.concatenate(part.solids)
        if part.name == "2-SLIDER-FIX":
            # The U-shaped mounting plate straddles the linear guide.
            shoulder = np.unique(t[:, :, 0].round(4))[2]
            yield "plate", part, cut(t, 0, shoulder, -1)
            # Exclude the shared back wall when finding the two ears.
            arms = cut(t, 0, shoulder + 1e-5, 1)
            for sign, label in [(-1, "lower"), (1, "upper")]:
                yield "plate_" + label, part, cut(arms, 1, part.center[1], sign)
        elif part.name == "2-RACK-1M":
            # The exposed teeth can pass a J2 screw head. A hull spanning
            # adjacent tooth tips fills the gaps. Split at the pitch midpoints.
            _, y, z = t.reshape(-1, 3).T
            side = np.sign(part.center[1] - clip.center[1])
            height = side * y
            tips = clusters(z[height < height.min() + .05], 1.)
            valleys = (tips[:-1] + tips[1:]) * .5
            edges = np.r_[z.min(), valleys, z.max()]
            # Split at the root fillet. A single hull containing the full
            # backing and one tooth extends past both sloping flanks.
            root = side * (height.min() + 2.25)
            yield "rack_back", part, cut(t, 1, root, side)
            teeth = cut(t, 1, root, -side)
            for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
                yield f"rack_{i}", part, slab(teeth, 2, lo, hi)
        elif part.name == "6-SLIDER":
            yield "slider", part, t


def palm_pieces(parts):
    # Split the wide rail ends from the narrow span and the central motor mount.
    for part in parts:
        t = np.concatenate(part.solids)
        if part.name in ("1-RAIL-BASE-2", "2-RAIL-BASE-1"):
            label = "cover" if part.name.startswith("1-") else "base"
            edge = abs(t[:, :, 2]).max()
            cuts = [-edge, -85, -32, -15, 15, 32, 85, edge]
            if label == "base":
                # The central flare narrows to the 9 mm span at +/-40 mm.
                cuts = [-edge, -85, -40, -32, -15, 15, 32, 40, 85, edge]
            for i, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
                # The vertical walls of the centre boss belong to the boss
                # only. Including them on the thin rails fills the reliefs.
                if label == "base":
                    if hi == -15:
                        hi -= 1e-5
                    if lo == 15:
                        lo += 1e-5
                piece = slab(t, 2, lo, hi)
                name = f"{label}_{i}"
                if label == "cover" and i in (2, 4):
                    # Separate the narrow back from the flared front at its shoulder.
                    yield name, part, cut(piece, 0, -209.6, 1)
                    yield name + "_back", part, cut(piece, 0, -209.60001, -1)
                else:
                    yield name, part, piece
        elif part.name == "1-O-CLIP":
            # Keep the two clamping ears outside the circular band separate.
            yield "collar", part, slab(t, 1, 190.498, 244.994)
            yield "collar_lower", part, cut(t, 1, 190.498, -1)
            yield "collar_upper", part, cut(t, 1, 244.994, 1)
        elif part.name == "9-XT30_2_2-V1":
            side = 1 if part.center[1] > 218 else -1
            label = "socket_upper" if side > 0 else "socket_lower"
            plane = side * ((side * t[:, :, 1]).max() - 3.2)
            yield label, part, cut(t, 1, plane, -side)
            yield label + "_plug", part, cut(t, 1, plane + side * 1e-5, side)
        else:
            label = {"9-M-RS00": "motor", "6-RAIL-170": "rail"}[part.name]
            yield label, part, t
