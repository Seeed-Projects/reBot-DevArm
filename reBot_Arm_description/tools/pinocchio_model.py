"""Build the eight-coordinate RS dynamics model without ROS or a separate SDK."""
from pathlib import Path

import pinocchio as pin

URDF = Path(__file__).resolve().parents[1] / "RS" / "urdf/reBot_Arm_RS.urdf"


def load_robot_model(path=URDF):
    """Return six arm joints and two finger slides for inverse/forward dynamics."""
    model = pin.buildModelFromUrdf(str(path))
    # The massless visual follower already contributes to the measured palm
    # inertia. Pinocchio 4.1 ABA does not support explicit mimic joints.
    if model.existJointName("pinion_joint"):
        gear = model.getJointId("pinion_joint")
        if model.inertias[gear].mass == 0:
            model = pin.buildReducedModel(model, [gear], pin.neutral(model))
    return model
