"""Estimate Exhibition OVR from skills and tune the authored ratings.

fit_ovr.py fits the ten affine models on the verified 1.00 player table.
Coefficients below are intercept first, then features() order, in 1/100000
units. Only aggregate weights are used. No individual reference ratings
are needed at pack build time.
"""
import rosterpack as rp


HITTING = ("contact_left contact_right power_left power_right batting_clutch "
           "plate_vision plate_discipline durability speed stealing arm_strength "
           "arm_accuracy fielding_ability reaction_time").split()
FIELDING = "durability fielding_ability reaction_time arm_strength arm_accuracy".split()
SCALE = 100000


def features(pos, ratings):
    attrs = ratings["attributes"]
    if pos in ("SP", "RP"):
        pitches = ratings["pitches"]
        return ([ratings["pitching"][k] for k in rp.PITCHING] +
                [attrs[k] for k in FIELDING] +
                [sum(q[k] for q in pitches) / len(pitches) for k in ("velocity_rating", "movement")])
    return [attrs[k] for k in HITTING] + ([attrs["blocking"]] if pos == "C" else [])


WEIGHTS = {
    "1B": (-51560, 11570, 17916, 20330, 25241, 4195, 8547, 6198, 4552, 4923, -156, 2406, 2707, 6153, 5478),
    "2B": (-29017, 10035, 14662, 14137, 21407, 5068, 6782, 6023, 4740, 8289, 4905, 5374, 7193, 6914, 8072),
    "3B": (-49639, 9986, 14740, 15031, 22605, 4590, 6174, 6488, 5418, 6883, 2049, 7944, 7079, 6610, 6947),
    "C": (-80695, 9657, 15016, 13443, 20856, 5074, 5954, 6194, 5057, 3699, 54, 7044, 7511, 8067, 8000, 7094),
    "CF": (-8172, 9920, 14806, 12630, 20346, 4638, 6055, 5873, 4970, 9224, 5009, 6375, 5178, 7887, 8381),
    "LF": (-22157, 9729, 14711, 15865, 23030, 4807, 6091, 6309, 4563, 7377, 4781, 5812, 6035, 5720, 6743),
    "RF": (-24505, 9882, 15098, 16185, 22834, 5035, 5785, 5788, 4286, 7083, 2286, 7181, 7442, 5314, 7479),
    "RP": (45134, 4287, 6616, 21204, 21502, 23500, 21306, 4545, -589, -623, 749, -276, 2742, 1221),
    "SP": (-21660, 9460, 3531, 24007, 19702, 27241, 24246, 4561, 2646, 1287, 1444, 767, 1636, 870),
    "SS": (-55888, 9657, 14333, 12982, 20581, 5196, 6554, 6024, 5129, 8741, 3893, 7471, 7730, 6722, 9065),
}


def estimate(pos, ratings):
    intercept, *weights = WEIGHTS[pos]
    values = features(pos, ratings)
    return (intercept + sum(w*v for w, v in zip(weights, values))) / SCALE


def calibrate(pos, ratings):
    """Shift a group together, preserving the original differences and jitter.

    Leave potential, stamina and repertoires alone. Round the common offset
    toward zero, then take at most one more step per skill to get as close
    as possible to the target before the game's integer rounding.
    """
    target = ratings["attributes"]["overall"]
    if pos in ("SP", "RP"):
        skills = ratings["pitching"]
        keys = rp.PITCHING[1:]
        weights = WEIGHTS[pos][2:2+len(keys)]
    else:
        skills = ratings["attributes"]
        keys = HITTING + (["blocking"] if pos == "C" else [])
        weights = WEIGHTS[pos][1:]

    delta = (target - estimate(pos, ratings)) * SCALE / sum(weights)
    shift = int(delta)
    for key in keys:
        skills[key] = max(0, min(99, skills[key] + shift))

    step = 1 if delta > 0 else -1
    error = abs(target - estimate(pos, ratings))
    for weight, key in sorted(zip(weights, keys), reverse=True):
        if weight <= 0 or not 0 <= skills[key]+step <= 99:
            continue
        skills[key] += step
        candidate = abs(target - estimate(pos, ratings))
        if candidate < error:
            error = candidate
        else:
            skills[key] -= step
    if error > 2:
        raise ValueError(f"cannot reach {pos} overall {target}")
    return ratings
