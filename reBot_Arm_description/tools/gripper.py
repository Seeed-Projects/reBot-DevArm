"""Synchronize the passive pinion when poses are written without a physics step."""
import mujoco


class Pinion:
    def __init__(self, model):
        eq = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_EQUALITY, "rack_pinion")
        self.enabled = eq >= 0  # older, user-supplied MJCFs have no pinion
        if self.enabled:
            joint = model.eq_obj1id[eq]
            self.qpos = model.jnt_qposadr[joint]
            self.dof = model.jnt_dofadr[joint]
            self.ratio = model.eq_data[eq, 1]

    def sync(self, data, travel):
        if self.enabled:
            data.qpos[self.qpos] = travel * self.ratio
            data.qvel[self.dof] = 0.0
