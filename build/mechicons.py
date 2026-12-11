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
    ("player", 1080): "corrupted-blood",
    ("player", 1082): "decay",
    ("player", 1086): "poison",
    ("player", 1088): "poison",
    ("player", 1090): "poison",
    ("player", 1092): "bleed",
    ("player", 1094): "bleed",
    ("player", 1096): "ignite",
    ("player", 1098): "ignite",
    ("player", 1100): "arcane-surge",
    ("player", 1104): "exposure",
    ("player", 1112): "armour-break",
    ("player", 1114): "fully-broken",
    ("player", 1116): "sundered",
    ("player", 1118): "impale",
    ("player", 1120): "impale",
    ("player", 1122): "impale",
    ("player", 1124): "frozen",
    ("player", 1130): "jagged-ground",
    ("player", 1132): "jagged-ground",
    ("player", 1134): "archon-undeath",
    ("player", 1142): "azmeri",
    ("player", 1144): "azmeri",
    ("player", 1146): "azmeri",
    ("player", 1148): "azmeri",
    ("player", 1150): "azmeri",
    ("player", 1152): "azmeri",
    ("player", 1154): "azmeri",
    ("player", 1156): "azmeri",
    ("player", 1158): "azmeri",
    ("player", 1160): "azmeri",
    ("player", 1170): "companion",
    ("player", 1172): "hazard",
}

# ---- 11 December update: representative item/passive icons for the summary cards
# ("wiki:<file name>" is resolved to the poe2wiki image URL by the build)
ICONS.update({
    "dance-with-death": "https://cdn.poe2db.tw/image/Art/2DArt/SkillIcons/passives/DancewithDeathKeystone.webp",
    "crossbow-bombard": "wiki:Bombard Crossbow inventory icon.png",
    "staff-ashen": "wiki:Ashen Staff inventory icon.png",
    "focus-twig": "wiki:Twig Focus inventory icon.png",
    "wand-attuned": "wiki:Attuned Wand inventory icon.png",
    "spear-forked": "wiki:Forked Spear inventory icon.png",
    "qstaff-crescent": "wiki:Crescent Quarterstaff inventory icon.png",
    "bow-tribal": "wiki:Tribal Bow inventory icon.png",
    "crossbow-dyad": "wiki:Dyad Crossbow inventory icon.png",
    "crossbow-alloy": "wiki:Alloy Crossbow inventory icon.png",
    "spear-helix": "wiki:Helix Spear inventory icon.png",
})
USE.update({
    ("passive", 1612): "dance-with-death",
    ("crossbow", 1753): "crossbow-bombard",
    ("items", 2702): "staff-ashen",
    ("items", 2714): "focus-twig",
    ("items", 2718): "wand-attuned",
    ("items", 2934): "spear-forked",
    ("items", 2992): "qstaff-crescent",
    ("items", 2998): "bow-tribal",
    ("items", 3012): "crossbow-dyad",
    ("items", 3026): "crossbow-alloy",
    ("items", 3072): "spear-helix",
})
