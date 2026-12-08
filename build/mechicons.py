# Icons for Core Mechanics entries (buff/debuff and passive icons from poe2db.tw's CDN).
# Keyed by the entry's line number in patchnotes.txt.
_B = "https://cdn.poe2db.tw/image/Art/2DArt/BuffIcons/"
_P = "https://cdn.poe2db.tw/image/Art/2DArt/SkillIcons/passives/"

ICONS = {
    "bleed": _B + "buffbleed.webp",
    "ignite": _B + "buffonfire.webp",
    "poison": _P + "PathFinder/PathfinderBrewConcoctionPoison.webp",
    "arcane-surge": _B + "ArcaneSurgeBuff.webp",
    "corrupted-blood": _B + "chargeblood.webp",
    "decay": _B + "Decay.webp",
    "armour-break": _P + "ArmourBreak1BuffIcon.webp",
    "fully-broken": _B + "ArmourBreak2BuffIcon.webp",
    "sundered": _B + "SunderedArmourBuffIcon.webp",
    "impale": _P + "ImpaleNode2.webp",
    "frozen": _B + "bufffrozen.webp",
    "jagged-ground": _B + "JaggedGroundBuff.webp",
    "archon-undeath": _B + "ArchonUndeath.webp",
    "azmeri": _P + "AtlasTrees/AzmeriSpiritsNode.webp",
    "companion": _P + "CompanionsNotable1.webp",
    "hazard": _P + "Trap.webp",
    "exposure": _P + "elementaldamage.webp",
}

# (section, line) -> icon key
USE = {
    ("player", 1044): "corrupted-blood",
    ("player", 1046): "decay",
    ("player", 1050): "poison",
    ("player", 1052): "poison",
    ("player", 1054): "poison",
    ("player", 1056): "bleed",
    ("player", 1058): "bleed",
    ("player", 1060): "ignite",
    ("player", 1062): "ignite",
    ("player", 1064): "arcane-surge",
    ("player", 1068): "exposure",
    ("player", 1076): "armour-break",
    ("player", 1078): "fully-broken",
    ("player", 1080): "sundered",
    ("player", 1082): "impale",
    ("player", 1084): "impale",
    ("player", 1086): "impale",
    ("player", 1088): "frozen",
    ("player", 1094): "jagged-ground",
    ("player", 1096): "jagged-ground",
    ("player", 1098): "archon-undeath",
    ("player", 1106): "azmeri",
    ("player", 1134): "companion",
    ("player", 1136): "hazard",
}
