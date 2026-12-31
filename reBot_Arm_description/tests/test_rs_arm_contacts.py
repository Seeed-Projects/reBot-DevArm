"""Regression poses for the B601-RS STEP contact model. No ROS or FCL required."""
import json
import runpy
from pathlib import Path

import mujoco as mj
import numpy as np
import pytest

MODELS = Path(__file__).resolve().parents[1] / "RS" / "mjcf"
LINKS = ("base_link", *(f"link{i}" for i in range(1, 7)))


@pytest.fixture(scope="module", params=["rs_arm.xml", "rs_grasp_scene.xml"])
def model(request):
    # These regression poses include several contacts with an optional mount.
    api = runpy.run_path(str(MODELS.parents[1] / "tools/wrist_cameras.py"))
    return api["load_with_wrist_camera"](MODELS / request.param)


def pairs(model, data):
    robot = set(LINKS) | {"gripper_end", "gripper_left", "gripper_right"}
    result = set()
    for contact in data.contact:
        names = frozenset(model.body(model.geom_bodyid[i]).name for i in contact.geom)
        if names <= robot:
            result.add(names)
    return result


def test_contact_assets(model):
    manifest = json.loads((MODELS.parent / "config/rs_step.json").read_text(encoding="utf8"))
    for name in LINKS:
        expected = {c["mesh"] for c in manifest["contacts"] if c["link"] == name}
        body = model.body(name).id
        ids = np.flatnonzero((model.geom_bodyid == body) & (model.geom_contype != 0))
        assert len(ids) >= 2
        assert {model.geom(i).name for i in ids} == expected
        for i in ids:
            assert model.mesh(model.geom_dataid[i]).name == model.geom(i).name
            assert model.geom_group[i] == 3 and model.geom_conaffinity[i] == 1


def test_folded_clearance(model):
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    assert not pairs(model, data)
    # The RS06 shoulder boss clears the green wrist stop at the folded pose.
    # Distance measured independently on the tessellated STEP surfaces.
    def geoms(name):
        return np.flatnonzero((model.geom_bodyid == model.body(name).id) & (model.geom_contype != 0))

    gap = min(mj.mj_geomDistance(model, data, a, b, .01, None)
              for a in geoms("link2") for b in geoms("link5"))
    assert gap * 1000 == pytest.approx(.7932, abs=.05)


def test_wrist_can_clear_forearm_and_contact_upper_arm(model):
    data = mj.MjData(model)
    # These are static collision probes, never motor targets.
    for angle in np.linspace(-2.8, 2.8, 13):
        data.joint("joint1").qpos[0] = angle
        mj.mj_forward(model, data)
        assert not pairs(model, data)
    data.qpos[:6] = [-1.23, .805, 2.2, -1.564, .448, .526]
    mj.mj_forward(model, data)
    assert not pairs(model, data)
    data.qpos[:6] = [0, .57, .06, -.44, -1.16, 0]
    mj.mj_forward(model, data)
    assert frozenset(("link2", "link5")) in pairs(model, data)


def test_base_mounting_slots(model):
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    # Restrict the rays to group 3 so the scene floor is ignored.
    group = np.array([0, 0, 0, 1, 0, 0], dtype=np.uint8)
    hit = np.empty(1, dtype=np.int32)

    def distance(x, y):
        return mj.mj_ray(model, data, np.array([x, y, .02]), np.array([0., 0., -1.]),
                         group, 1, -1, hit)

    alpha = model.geom_rgba[:, 3].copy()
    try:
        model.geom_rgba[model.geom_group == 3, 3] = 1
        for sx in (-1, 1):
            for sy in (-1, 1):
                assert distance(sx * .045, sy * .095) < 0
                assert distance(sx * .060, sy * .095) == pytest.approx(.01, abs=1e-6)
    finally:
        model.geom_rgba[:, 3] = alpha


def test_step_clearances_and_exposed_screws(model):
    data = mj.MjData(model)
    # Static probes from seeds 523 and 991. Other body pairs may intersect.
    clear = [
        ("link2", "link4", [-1.73319634, 1.83695153, .07096042, -1.47452932, .92344552, -1.65812755]),
        ("link1", "link6", [-2.1050242, 3.0055737, .22361144, -1.23584532, .04817764, .30459056]),
        ("base_link", "link3", [-1.27440869, 3.08540568, .55444823, -.73423194, -1.31657995, .92569667]),
        ("link1", "link5", [2.14068449, .59228339, .28268477, -1.54459494, -1.06478855, 2.7430609]),
        ("link1", "link3", [2.77247951, 2.68835002, .07018812, .5576071, 1.29560158, 1.62213357]),
        ("link2", "gripper_end", [1.50582158, 2.32485335, .32763239, -1.55844406, 1.23450292, 1.06414181]),
    ]
    clear.append(("link1", "gripper_end", clear[1][2]))
    for a, b, pose in clear:
        data.qpos[:6] = pose
        mj.mj_forward(model, data)
        assert frozenset((a, b)) not in pairs(model, data)
    data.qpos[:6] = [-2.50478592, 1.68389944, .04025094, -1.14476008, 1.02865485, .3699403]
    mj.mj_forward(model, data)
    assert any({model.geom(i).name for i in c.geom} ==
               {"link2_7_hm3_8_4_collision", "gripper_end_collar_lower_collision"} for c in data.contact)


def test_palm_meets_j2_screw_but_rack_valleys_stay_open(model):
    # FCL surface intersections from the extended seed-523 scan. Each probe
    # has independent jaw travel. Only the named pair is relevant.
    data = mj.MjData(model)

    def contacts(pose, slide):
        data.qpos[:6] = pose
        for name in ("joint7", "joint_left", "joint_right"):
            data.joint(name).qpos[0] = slide
        data.joint("pinion_joint").qpos[0] = slide * model.equality("rack_pinion").data[1]
        mj.mj_fwdPosition(model, data)
        return [tuple(model.geom(i).name for i in c.geom) for c in data.contact if c.dist <= 0]

    hits = contacts([-.44379808, 3.00002767, .35620528, -1.17554788, -1.12121442, 2.24421458], .04922537)
    assert any(any(n.startswith("link2_7_hm3_30_") for n in pair) and
               any(n.startswith("gripper_end_") for n in pair) for pair in hits)
    contacts([1.95564043, 1.27664333, .37715442, -1.37189902, -.42152135, 1.37916344], .03298424)
    assert frozenset(("link2", "gripper_right")) not in pairs(model, data)
    hits = contacts([.88343782, .46943795, .29246919, -1.46909105, .65523745, -1.54488963], .04100234)
    assert not any(any(n.startswith("link2_") for n in pair) and
                   any(n.startswith("wrist_d405_") for n in pair) for pair in hits)


def test_base_clearance_with_calibrated_axes(model):
    # These folded poses have a positive FCL surface gap after centring J1.
    # Check each pair directly, including both users of the shared camera mount.
    samples = [
        (("wrist_d435i_", "wrist_gemini2_"), [.94475840, 1.76970423, .02821968, .11822940, -.71939194, -1.89910025]),
        (("link5_",), [-2.57297337, 2.67744474, .12320856, -1.41691485, -1.14990146, 1.87944436]),
        (("link4_",), [.98214276, 2.46790437, .30503839, -.47664987, -.50403272, 1.94072734]),
        (("gripper_end_",), [2.59122777, 1.08530871, .33731748, -1.38960654, .51150657, -2.19838826]),
        (("link4_",), [-2.14040102, 2.77264203, .45184718, -.83492247, -.20847417, -.75928213]),
        # Seed 601: two motor faces, a projecting plug and the curved camera seat.
        (("link5_",), [1.80418559, 1.96034222, .22680935, -.15194319, -.04508093, .38665596]),
        (("link5_",), [-2.72835761, 2.82017226, .09473597, -1.2582074, -.96280379, -.16946561]),
        (("link3_",), [-.95474649, 2.34045484, .04026012, .16195429, -1.36653037, -1.05845733]),
        (("wrist_d435i_", "wrist_gemini2_"), [.59207804, 2.96096274, .55165152, -1.05395615, -1.18885034, -1.06176069]),
    ]
    data = mj.MjData(model)
    hulls = np.flatnonzero(model.geom_group == 3)
    base = [i for i in hulls if model.geom_bodyid[i] == model.body("base_link").id]
    for names, pose in samples:
        data.qpos[:6] = pose
        mj.mj_fwdPosition(model, data)
        for prefix in names:
            moving = [i for i in hulls if model.geom(i).name.startswith(prefix)]
            gap = min(mj.mj_geomDistance(model, data, a, b, .01, None) for a in base for b in moving)
            assert gap > 0, (prefix, pose, gap)


def test_j3_clamp_clears_base_then_makes_contact(model):
    # FCL seed 1227016, zero-based sample 5812. The plate edge clears
    # the straight tab by 0.15455 mm, then meets it 1 mrad farther in.
    data = mj.MjData(model)
    data.qpos[:6] = [-1.46710370, 2.79060649, .44840991, .65848390, 1.17363306, .92080188]
    mj.mj_fwdPosition(model, data)
    plate = {i for i in range(model.ngeom) if model.geom(i).name.startswith("base_link_1_base_plate_")}
    clamp = {i for i in range(model.ngeom) if model.geom(i).name.startswith("link3_1_o_clip_")}
    gap = min(mj.mj_geomDistance(model, data, a, b, .005, None) for a in plate for b in clamp)
    assert gap * 1000 == pytest.approx(.15455, abs=.01)
    assert frozenset(("base_link", "link3")) not in pairs(model, data)

    data.joint("joint3").qpos[0] -= .001
    mj.mj_fwdPosition(model, data)
    assert any(c.dist < 0 and plate.intersection(c.geom) and clamp.intersection(c.geom)
               for c in data.contact)


def test_uvc_mount_reaches_exposed_j1_screw(model):
    # Static surface intersection from seed 601. The adjacent cheek itself
    # is more than 1 mm away. Query the UVC mount even when D405 is selected.
    data = mj.MjData(model)
    data.qpos[:6] = [-.00660917, 3.13012545, .49552090, -1.18402650, -.11462705, 3.04026430]
    mj.mj_fwdPosition(model, data)
    hulls = np.flatnonzero(model.geom_group == 3)
    screws = [i for i in hulls if model.geom(i).name.startswith("link1_7_hm4_16_")]
    mount = [i for i in hulls if model.geom(i).name.startswith("wrist_uvc32_mount_")]
    assert min(mj.mj_geomDistance(model, data, a, b, .01, None) for a in screws for b in mount) < 0
