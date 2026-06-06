"""All battle data. Colors are (R, G, B) tuples. Coordinates are in 1000x700 logical space."""
from dataclasses import dataclass, field
from typing import Optional


def c(h: str) -> tuple:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


@dataclass
class TerrainFeature:
    id: str
    points: list
    closed: bool = False
    fill_color: Optional[tuple] = None
    stroke_color: Optional[tuple] = None
    line_width: int = 1
    label: Optional[str] = None
    label_x: Optional[float] = None
    label_y: Optional[float] = None


@dataclass
class Unit:
    id: str
    name: str
    troops: int
    x: float
    y: float


@dataclass
class Side:
    id: str
    name: str
    color: tuple
    dead_color: tuple
    units: list = field(default_factory=list)


@dataclass
class PhaseMovement:
    unit_id: str
    target_x: float
    target_y: float


@dataclass
class CasualtyEvent:
    time: float
    unit_id: str
    casualties: int
    annotation: Optional[str] = None
    annotation_x: Optional[float] = None
    annotation_y: Optional[float] = None


@dataclass
class Phase:
    name: str
    time_label: str
    description: str
    duration_ms: int
    movements: list = field(default_factory=list)
    events: list = field(default_factory=list)


@dataclass
class Battle:
    id: str
    name: str
    date: str
    location: str
    description: str
    sources: list
    troops_per_dot: int
    bg_color: tuple
    terrain: list
    sides: list
    phases: list
    outcome: str


# ─────────────────────────────────────────────────────────────────────────────
# THERMOPYLAE  480 BC
# ─────────────────────────────────────────────────────────────────────────────
THERMOPYLAE = Battle(
    id="thermopylae", name="Battle of Thermopylae",
    date="August 480 BC", location="Thermopylae Pass, Central Greece",
    description=(
        "Persian King Xerxes I led a massive invasion of Greece. "
        "King Leonidas commanded ~7,000 Greek soldiers defending the narrow "
        "coastal pass at Thermopylae. For two days the Greeks held the entire "
        "Persian army. On day three, traitor Ephialtes revealed the Anopaea "
        "mountain path. The 300 Spartans and 700 Thespians made a final stand."
    ),
    outcome="Persian victory. All 300 Spartans and 700 Thespians killed. "
            "Their sacrifice became a timeless symbol of courage.",
    sources=[
        {"name": "Herodotus, Histories VII", "url": "https://www.livius.org/articles/battle/thermopylae-480-bce/"},
        {"name": "World History Encyclopedia", "url": "https://www.worldhistory.org/thermopylae/"},
        {"name": "Britannica", "url": "https://www.britannica.com/event/Battle-of-Thermopylae-Greek-history-480-BC"},
    ],
    troops_per_dot=100,
    bg_color=c("#d4c8a2"),
    terrain=[
        TerrainFeature("sea", [[0,0],[1000,0],[1000,162],[900,168],[600,156],[300,163],[0,166]],
                       closed=True, fill_color=c("#3a7bc8"), label="Malian Gulf", label_x=500, label_y=88),
        TerrainFeature("pass", [[0,166],[300,163],[600,156],[900,168],[1000,162],[1000,362],[720,352],[420,355],[130,358],[0,368]],
                       closed=True, fill_color=c("#e0d4b0")),
        TerrainFeature("mountains", [[0,368],[130,358],[420,355],[720,352],[1000,362],[1000,700],[0,700]],
                       closed=True, fill_color=c("#8a7a62"), label="Kallidromos Mts.", label_x=500, label_y=570),
        TerrainFeature("wall", [[442,164],[442,360]], stroke_color=c("#4a4a3a"), line_width=5,
                       label="Phocian Wall", label_x=490, label_y=268),
        TerrainFeature("anopaea", [[440,360],[500,395],[580,420],[700,440],[850,442],[1000,435]],
                       stroke_color=c("#a09070"), line_width=2, label="Anopaea Path", label_x=720, label_y=480),
    ],
    sides=[
        Side("greek", "Greek Alliance", c("#c8351a"), c("#7a3020"), units=[
            Unit("spartans",      "300 Spartans",    300,    430, 262),
            Unit("thespians",     "Thespians",        700,    480, 258),
            Unit("allied",        "Allied Hoplites",  5700,   540, 260),
            Unit("phocians",      "Phocians",         1000,   620, 395),
        ]),
        Side("persian", "Persian Empire", c("#1a3a9a"), c("#152060"), units=[
            Unit("medes",          "Medes & Kissians", 10000,  870, 255),
            Unit("immortals",      "The Immortals",    10000,  920, 268),
            Unit("great-army",     "Persian Army",     100000, 960, 278),
            Unit("flankers",       "Flanking Force",   20000,  970, 340),
        ]),
    ],
    phases=[
        Phase("Day 1 — Persian Assault", "480 BC, Day 1 – Morning",
              "Xerxes sends Medes and Kissians first. They outnumber the Greeks but cannot "
              "exploit numbers in the narrow pass. Greek hoplites fight in relays; their longer "
              "spears and tight phalanx repel wave after wave. Persian losses are staggering.",
              14000,
              movements=[
                  PhaseMovement("medes", 480, 260), PhaseMovement("immortals", 840, 265),
                  PhaseMovement("great-army", 930, 275), PhaseMovement("flankers", 960, 345),
              ],
              events=[
                  CasualtyEvent(0.2,  "medes",    1500, "Medes repulsed!", 480, 240),
                  CasualtyEvent(0.5,  "medes",    1800),
                  CasualtyEvent(0.7,  "spartans",  80),
                  CasualtyEvent(0.85, "medes",    1200, "Greeks rotate fresh troops", 490, 235),
                  CasualtyEvent(0.9,  "allied",     80),
              ]),
        Phase("Day 1 — Immortals Attack", "480 BC, Day 1 – Afternoon",
              "Xerxes commits his elite Immortals. They fight in a more disciplined manner "
              "but still cannot break the Greek line. The narrow pass negates their numbers entirely.",
              11000,
              movements=[
                  PhaseMovement("immortals", 490, 262), PhaseMovement("medes", 600, 262),
                  PhaseMovement("great-army", 920, 272),
              ],
              events=[
                  CasualtyEvent(0.3, "immortals", 800, "Immortals also fail!", 490, 238),
                  CasualtyEvent(0.6, "immortals", 900),
                  CasualtyEvent(0.8, "spartans",   40),
                  CasualtyEvent(0.9, "allied",      60),
              ]),
        Phase("Day 2 — Continued Assaults", "480 BC, Day 2",
              "Xerxes renews his assaults with fresh units. The Greeks continue their rotating "
              "tactic. Persian losses vastly outpace the Greeks. Xerxes reportedly strikes his "
              "throne three times in anguish.",
              12000,
              movements=[
                  PhaseMovement("medes", 530, 260), PhaseMovement("immortals", 520, 264),
                  PhaseMovement("great-army", 880, 270),
              ],
              events=[
                  CasualtyEvent(0.3, "medes",     1500),
                  CasualtyEvent(0.5, "immortals", 1200, "3rd day — all waves fail", 750, 220),
                  CasualtyEvent(0.7, "great-army",  500),
                  CasualtyEvent(0.8, "spartans",     30),
                  CasualtyEvent(0.9, "allied",       100),
              ]),
        Phase("Day 3 — Ephialtes Betrayal", "480 BC, Day 3 – Dawn",
              "Local Greek traitor Ephialtes reveals the Anopaea mountain path. The Immortals "
              "are guided around the mountains overnight. The Phocian guard withdraws rather than "
              "hold the path. Word reaches Leonidas: the Greeks are surrounded.",
              13000,
              movements=[
                  PhaseMovement("flankers", 440, 430),
                  PhaseMovement("phocians", 630, 360),
                  PhaseMovement("allied",   700, 260),
                  PhaseMovement("medes",    540, 260),
                  PhaseMovement("immortals",540, 266),
              ],
              events=[
                  CasualtyEvent(0.25, "phocians", 200, "Anopaea path betrayed!", 700, 430),
                  CasualtyEvent(0.6,  "allied",   300, "Most Greeks ordered to withdraw", 680, 245),
                  CasualtyEvent(0.85, "flankers", 200),
              ]),
        Phase("Day 3 — Final Stand", "480 BC, Day 3 – Morning",
              "Leonidas dismisses most allies. The 300 Spartans and 700 Thespians hold the pass "
              "as the Persian flanking force closes from behind. Leonidas charges forward to die "
              "in the field. The last survivors are buried under Persian arrows. Not one Spartan survives.",
              18000,
              movements=[
                  PhaseMovement("spartans",  400, 270), PhaseMovement("thespians",  440, 268),
                  PhaseMovement("allied",    850, 260), PhaseMovement("flankers",   420, 340),
                  PhaseMovement("medes",     430, 260), PhaseMovement("immortals",  460, 265),
                  PhaseMovement("great-army",760, 268),
              ],
              events=[
                  CasualtyEvent(0.15, "spartans",   60,  "Leonidas charges!", 400, 248),
                  CasualtyEvent(0.25, "medes",      800),
                  CasualtyEvent(0.35, "thespians",  200),
                  CasualtyEvent(0.45, "spartans",    80),
                  CasualtyEvent(0.55, "immortals",  600, "Greeks fight to the death", 430, 238),
                  CasualtyEvent(0.65, "thespians",  300),
                  CasualtyEvent(0.70, "spartans",    80),
                  CasualtyEvent(0.80, "thespians",  200),
                  CasualtyEvent(0.85, "spartans",    80, "Last Spartans fall", 420, 248),
                  CasualtyEvent(0.92, "medes",      400),
              ]),
    ],
)

# ─────────────────────────────────────────────────────────────────────────────
# HASTINGS  1066
# ─────────────────────────────────────────────────────────────────────────────
HASTINGS = Battle(
    id="hastings", name="Battle of Hastings",
    date="14 October 1066", location="Senlac Hill, near Hastings, England",
    description=(
        "William, Duke of Normandy, claimed the English throne after Edward the Confessor's death. "
        "Harold Godwinson force-marched south after defeating Vikings at Stamford Bridge. "
        "Harold deployed ~8,000 men on Senlac Ridge in a tight shield wall. "
        "The battle lasted a full day — Harold was killed, breaking English resistance."
    ),
    outcome="Norman victory. Harold II killed. William the Conqueror crowned on Christmas Day 1066, "
            "permanently transforming English language, law, and culture.",
    sources=[
        {"name": "English Heritage Battlefield Report", "url": "https://historicengland.org.uk/content/docs/listing/battlefields/hastings/"},
        {"name": "World History Encyclopedia", "url": "https://www.worldhistory.org/Battle_of_Hastings/"},
        {"name": "Britannica", "url": "https://www.britannica.com/event/Battle-of-Hastings"},
    ],
    troops_per_dot=15,
    bg_color=c("#6b8a40"),
    terrain=[
        TerrainFeature("senlac-ridge",
                       [[50,192],[180,186],[340,183],[500,178],[660,183],[820,186],[960,192],[960,252],[820,256],[660,248],[500,244],[340,248],[180,252],[50,256]],
                       closed=True, fill_color=c("#82aa52"), stroke_color=c("#5a8232"), line_width=1,
                       label="Senlac Ridge", label_x=500, label_y=220),
        TerrainFeature("caldbec-hill",
                       [[380,80],[500,70],[620,80],[640,130],[500,140],[360,130]],
                       closed=True, fill_color=c("#7a9e48"), stroke_color=c("#5a7e38"),
                       label="Caldbec Hill", label_x=500, label_y=105),
        TerrainFeature("marsh-w", [[0,310],[110,308],[120,400],[0,420]], closed=True, fill_color=c("#5a7a5a")),
        TerrainFeature("marsh-e", [[880,305],[1000,295],[1000,430],[870,415]], closed=True, fill_color=c("#5a7a5a")),
        TerrainFeature("forest",  [[0,620],[1000,620],[1000,700],[0,700]],
                       closed=True, fill_color=c("#2a5a1a"), label="Andresweald Forest", label_x=500, label_y=660),
        TerrainFeature("road",
                       [[488,700],[490,600],[492,500],[494,400],[496,300],[498,200],[500,100],[502,0]],
                       stroke_color=c("#c4a077"), line_width=10, label="Road to Hastings", label_x=548, label_y=650),
    ],
    sides=[
        Side("anglo-saxon", "Anglo-Saxon England", c("#c8a020"), c("#7a6010"), units=[
            Unit("huscarls",   "Huscarls (Harold)", 2000, 500, 232),
            Unit("fyrd-left",  "Fyrd — Left",       3000, 268, 240),
            Unit("fyrd-right", "Fyrd — Right",      3000, 732, 240),
        ]),
        Side("norman", "Duchy of Normandy", c("#1a40b0"), c("#102880"), units=[
            Unit("archers",       "Norman Archers",         1500, 500, 490),
            Unit("breton-left",   "Bretons (Left)",          2500, 238, 560),
            Unit("norman-center", "Normans (Center)",        3000, 500, 590),
            Unit("franco-right",  "Franco-Flemish (Right)",  2000, 762, 560),
        ]),
    ],
    phases=[
        Phase("Norman Advance", "14 Oct 1066 — ~9:00 AM",
              "William orders his army forward. Norman archers lead, followed by infantry, "
              "with cavalry in the rear. The English shield wall stands firm on Senlac Ridge. "
              "Archers struggle to shoot uphill effectively.",
              10000,
              movements=[
                  PhaseMovement("archers",       500, 400), PhaseMovement("breton-left",   238, 470),
                  PhaseMovement("norman-center", 500, 490), PhaseMovement("franco-right",  762, 470),
              ],
              events=[
                  CasualtyEvent(0.6, "archers",  80),
                  CasualtyEvent(0.8, "huscarls", 60, "Arrows fall short uphill", 500, 268),
              ]),
        Phase("Shield Wall Assault", "14 Oct 1066 — ~10:00 AM–12:00 PM",
              "Norman infantry charge up the ridge. The Anglo-Saxon shield wall holds magnificently. "
              "Huscarls wield deadly two-handed battle-axes. William has three horses killed under him.",
              18000,
              movements=[
                  PhaseMovement("archers",       500, 368), PhaseMovement("breton-left",   238, 372),
                  PhaseMovement("norman-center", 500, 360), PhaseMovement("franco-right",  762, 372),
              ],
              events=[
                  CasualtyEvent(0.15, "norman-center", 300, "Shield wall holds!", 500, 242),
                  CasualtyEvent(0.25, "huscarls",       150),
                  CasualtyEvent(0.35, "breton-left",    250),
                  CasualtyEvent(0.45, "norman-center",  350),
                  CasualtyEvent(0.55, "fyrd-left",      200),
                  CasualtyEvent(0.65, "franco-right",   200, "Attacks repulsed", 760, 345),
                  CasualtyEvent(0.75, "huscarls",       150),
                  CasualtyEvent(0.85, "archers",        100),
                  CasualtyEvent(0.9,  "fyrd-right",     150),
              ]),
        Phase("Feigned Retreat", "14 Oct 1066 — ~1:00 PM–2:00 PM",
              "The Breton left flank appears to break and flee. Part of the English fyrd "
              "abandons the shield wall to pursue — exactly what William needed. "
              "Norman cavalry wheels and cuts down the pursuing English in the open.",
              14000,
              movements=[
                  PhaseMovement("breton-left",  238, 520), PhaseMovement("fyrd-left",   268, 370),
                  PhaseMovement("fyrd-right",   732, 350),
              ],
              events=[
                  CasualtyEvent(0.2,  "fyrd-left",   400, "Fyrd breaks formation!", 268, 358),
                  CasualtyEvent(0.4,  "breton-left", 150),
                  CasualtyEvent(0.55, "fyrd-left",   600, "Cavalry turns on pursuers", 268, 388),
                  CasualtyEvent(0.7,  "fyrd-right",  450),
                  CasualtyEvent(0.85, "huscarls",    200),
              ]),
        Phase("Norman Breakthrough", "14 Oct 1066 — ~3:00 PM–4:00 PM",
              "With gaps in the shield wall, Norman cavalry and infantry surge through. "
              "Harold is killed — tradition says by an arrow to the eye. "
              "Without Harold the Anglo-Saxon army dissolves and flees into Andresweald Forest.",
              16000,
              movements=[
                  PhaseMovement("breton-left",   268, 290), PhaseMovement("norman-center", 500, 268),
                  PhaseMovement("franco-right",  732, 290), PhaseMovement("archers",       500, 310),
                  PhaseMovement("huscarls",      500, 248), PhaseMovement("fyrd-left",     268, 450),
                  PhaseMovement("fyrd-right",    732, 420),
              ],
              events=[
                  CasualtyEvent(0.2,  "huscarls",      400),
                  CasualtyEvent(0.3,  "norman-center", 250),
                  CasualtyEvent(0.42, "huscarls",      500, "Harold is slain!", 500, 225),
                  CasualtyEvent(0.55, "fyrd-left",     400),
                  CasualtyEvent(0.65, "fyrd-right",    600, "Anglo-Saxons rout!", 500, 400),
                  CasualtyEvent(0.8,  "huscarls",      300),
              ]),
    ],
)

# ─────────────────────────────────────────────────────────────────────────────
# WATERLOO  1815
# ─────────────────────────────────────────────────────────────────────────────
WATERLOO = Battle(
    id="waterloo", name="Battle of Waterloo",
    date="18 June 1815", location="Mont-Saint-Jean, Belgium",
    description=(
        "Napoleon's final battle. He sought to defeat Wellington's Anglo-Allied army and "
        "Blücher's Prussians separately. Wellington held a defensive ridge at Mont-Saint-Jean. "
        "French assaults on Hougoumont and the Allied center failed. "
        "Prussian arrival on the French right flank sealed Napoleon's fate."
    ),
    outcome="Decisive Allied/Prussian victory. Napoleon abdicated and was exiled to Saint Helena. "
            "The Napoleonic Wars ended.",
    sources=[
        {"name": "National Army Museum", "url": "https://www.nam.ac.uk/explore/battle-waterloo"},
        {"name": "Britannica", "url": "https://www.britannica.com/event/Battle-of-Waterloo"},
        {"name": "Napoleon-series.org OOB", "url": "https://www.napoleon-series.org/nafzigger/815FBF.pdf"},
    ],
    troops_per_dot=100,
    bg_color=c("#6b8845"),
    terrain=[
        TerrainFeature("forest-soignes", [[0,0],[1000,0],[1000,118],[0,118]],
                       closed=True, fill_color=c("#1e4a16"), label="Forest of Soignes", label_x=500, label_y=62),
        TerrainFeature("allied-ridge",
                       [[0,220],[200,214],[400,208],[500,204],[600,208],[800,214],[1000,220],[1000,272],[800,266],[600,260],[500,256],[400,258],[200,264],[0,270]],
                       closed=True, fill_color=c("#82aa55"), stroke_color=c("#5a8235"),
                       label="Mont-Saint-Jean Ridge", label_x=290, label_y=238),
        TerrainFeature("hougoumont", [[158,282],[228,282],[228,348],[158,348]],
                       closed=True, fill_color=c("#a08850"), stroke_color=c("#7a6838"), line_width=2,
                       label="Hougoumont", label_x=193, label_y=270),
        TerrainFeature("la-haye-sainte", [[470,360],[518,360],[518,400],[470,400]],
                       closed=True, fill_color=c("#a08850"), stroke_color=c("#7a6838"), line_width=2,
                       label="La Haye Sainte", label_x=494, label_y=350),
        TerrainFeature("brussels-road",
                       [[488,0],[490,100],[492,200],[494,300],[496,400],[497,500],[498,600],[499,700]],
                       stroke_color=c("#c4a077"), line_width=10, label="Brussels Road", label_x=550, label_y=180),
        TerrainFeature("belle-alliance", [[478,590],[522,590],[522,618],[478,618]],
                       closed=True, fill_color=c("#a08850"), stroke_color=c("#7a6838"),
                       label="La Belle Alliance", label_x=500, label_y=582),
    ],
    sides=[
        Side("french",   "French Empire",          c("#1535aa"), c("#0d2268"), units=[
            Unit("old-guard",   "Imperial Guard",     12000, 500, 668),
            Unit("derlon",      "D'Erlon I Corps",    16000, 370, 625),
            Unit("reille",      "Reille II Corps",    25000, 195, 600),
            Unit("ney-cavalry", "Ney's Cavalry",      15000, 498, 640),
            Unit("lobau",       "Lobau VI Corps",     6000,  700, 635),
        ]),
        Side("allied",   "Anglo-Allied (Wellington)", c("#c01832"), c("#801020"), units=[
            Unit("allied-left",  "I Corps (left)",     25000, 228, 238),
            Unit("allied-right", "II Corps (right)",   25000, 610, 228),
            Unit("allied-res",   "Artillery Reserve",  10000, 462, 200),
            Unit("allied-cav",   "Allied Cavalry",     16000, 790, 205),
        ]),
        Side("prussian", "Prussian Army (Blücher)",  c("#1a6a28"), c("#104018"), units=[
            Unit("bulow",  "Bülow IV Corps", 30000, 1120, 342),
            Unit("zieten", "Zieten I Corps", 12000, 1120, 218),
        ]),
    ],
    phases=[
        Phase("Hougoumont Attack", "18 June 1815 — 9:00 AM–1:00 PM",
              "Reille's II Corps attacks Hougoumont farm on Wellington's right. The garrison "
              "(British Guards and Nassauers) holds all day, consuming French reserves. "
              "Napoleon's intended diversion becomes a costly obsession.",
              14000,
              movements=[
                  PhaseMovement("reille", 195, 440),
              ],
              events=[
                  CasualtyEvent(0.2,  "reille",      1200, "French assault Hougoumont", 192, 315),
                  CasualtyEvent(0.45, "reille",      1800),
                  CasualtyEvent(0.6,  "allied-left",  400, "Hougoumont holds!", 193, 280),
                  CasualtyEvent(0.8,  "reille",      1200),
                  CasualtyEvent(0.9,  "allied-left",  300),
              ]),
        Phase("D'Erlon's Grand Assault", "18 June 1815 — 1:00 PM–3:00 PM",
              "D'Erlon launches 16,000 infantry in four massive columns against Wellington's "
              "left-center. British musketry and artillery devastate the columns. "
              "The Scots Greys charge and break the attack but over-pursue and are cut down.",
              14000,
              movements=[
                  PhaseMovement("derlon",      370, 310),
                  PhaseMovement("allied-cav",  440, 340),
              ],
              events=[
                  CasualtyEvent(0.15, "derlon",      2000, "D'Erlon attacks!", 370, 298),
                  CasualtyEvent(0.3,  "allied-left", 2000),
                  CasualtyEvent(0.45, "allied-cav",  2000, "Scots Greys charge!", 420, 328),
                  CasualtyEvent(0.55, "derlon",      2500),
                  CasualtyEvent(0.7,  "ney-cavalry",  800, "Lancers cut overextended cavalry", 430, 388),
                  CasualtyEvent(0.8,  "allied-cav",  1500),
              ]),
        Phase("Ney's Cavalry Charges", "18 June 1815 — 3:00 PM–6:00 PM",
              "Marshal Ney commits massed cavalry against the Allied ridge without infantry support. "
              "Wellington's infantry form impenetrable squares. The French cavalry ride round and "
              "round the squares but cannot break them. La Haye Sainte falls at 6pm.",
              16000,
              movements=[
                  PhaseMovement("ney-cavalry", 498, 278),
              ],
              events=[
                  CasualtyEvent(0.1,  "ney-cavalry", 1200, "Cavalry charges Allied squares!", 498, 258),
                  CasualtyEvent(0.25, "allied-right",  800),
                  CasualtyEvent(0.35, "ney-cavalry", 2000),
                  CasualtyEvent(0.5,  "allied-left", 1000),
                  CasualtyEvent(0.6,  "ney-cavalry", 1500, "Squares hold!", 498, 242),
                  CasualtyEvent(0.7,  "derlon",      1000, "La Haye Sainte falls!", 494, 380),
                  CasualtyEvent(0.8,  "allied-res",  1200),
                  CasualtyEvent(0.9,  "ney-cavalry", 1000),
              ]),
        Phase("Prussian Arrival", "18 June 1815 — 4:00 PM–7:00 PM",
              "Bülow's IV Corps arrives on the French right at Plancenoit. Napoleon sends Lobau "
              "and Young Guard to hold them. Zieten's corps arrives to reinforce Wellington's left. "
              "The French are now fighting on two fronts.",
              13000,
              movements=[
                  PhaseMovement("bulow",  768, 352), PhaseMovement("zieten", 760, 228),
                  PhaseMovement("lobau",  798, 488),
              ],
              events=[
                  CasualtyEvent(0.15, "bulow",  3000, "Prussians attack Plancenoit!", 830, 390),
                  CasualtyEvent(0.3,  "lobau",  1000),
                  CasualtyEvent(0.45, "bulow",  2500),
                  CasualtyEvent(0.65, "zieten",  800, "Prussians reinforce Allied left", 800, 225),
              ]),
        Phase("Old Guard Repulsed & Rout", "18 June 1815 — 7:00 PM–9:00 PM",
              "Napoleon commits the Old Guard in a final assault. For the first time in history "
              "the Guard is repulsed. 'La Garde recule!' sweeps the French army. "
              "Wellington signals a general advance. The French army dissolves.",
              14000,
              movements=[
                  PhaseMovement("old-guard",   500, 355),
                  PhaseMovement("derlon",      380, 520), PhaseMovement("reille",      195, 540),
                  PhaseMovement("ney-cavalry", 480, 520), PhaseMovement("bulow",       680, 460),
                  PhaseMovement("allied-left", 228, 380), PhaseMovement("allied-right",610, 380),
              ],
              events=[
                  CasualtyEvent(0.15, "old-guard", 2000, "Old Guard advances!", 500, 338),
                  CasualtyEvent(0.4,  "old-guard", 3500, '"La Garde recule!"', 500, 328),
                  CasualtyEvent(0.5,  "derlon",    3000, "General rout begins!", 400, 490),
                  CasualtyEvent(0.6,  "reille",    3500),
                  CasualtyEvent(0.7,  "ney-cavalry",2000),
                  CasualtyEvent(0.85, "lobau",     2000),
                  CasualtyEvent(0.9,  "old-guard", 2000),
              ]),
    ],
)

# ─────────────────────────────────────────────────────────────────────────────
# GETTYSBURG  1863
# ─────────────────────────────────────────────────────────────────────────────
GETTYSBURG = Battle(
    id="gettysburg", name="Battle of Gettysburg",
    date="July 1–3, 1863", location="Gettysburg, Pennsylvania, USA",
    description=(
        "The largest battle ever fought in the Western Hemisphere. Lee invaded Pennsylvania "
        "seeking a decisive victory. Meade's Army of the Potomac intercepted him near Gettysburg. "
        "Three days of brutal fighting ended in Confederate defeat. "
        "Lee's famous Pickett's Charge on Day 3 was repulsed with catastrophic losses."
    ),
    outcome="Union victory. ~51,000 combined casualties. Lee retreated to Virginia. "
            "The Confederacy never invaded the North again.",
    sources=[
        {"name": "National Park Service", "url": "https://www.nps.gov/gett/learn/historyculture/aop-orderofbattle.htm"},
        {"name": "Stone Sentinels", "url": "https://gettysburg.stonesentinels.com/armies/"},
        {"name": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Battle_of_Gettysburg"},
    ],
    troops_per_dot=100,
    bg_color=c("#8a9e6e"),
    terrain=[
        TerrainFeature("gettysburg-town",
                       [[408,122],[558,122],[564,198],[406,202]],
                       closed=True, fill_color=c("#c0a882"), stroke_color=c("#8a7858"),
                       label="Gettysburg", label_x=482, label_y=155),
        TerrainFeature("cemetery-ridge",
                       [[548,192],[580,248],[586,348],[582,448],[576,548],[568,642],[546,644],[540,548],[542,448],[544,348],[542,248],[540,192]],
                       closed=True, fill_color=c("#9ab872"), stroke_color=c("#6a8852"),
                       label="Cemetery Ridge", label_x=620, label_y=420),
        TerrainFeature("cemetery-hill",
                       [[558,188],[620,185],[638,228],[608,248],[558,252],[536,228]],
                       closed=True, fill_color=c("#a8c882"), stroke_color=c("#689852"),
                       label="Cemetery Hill", label_x=592, label_y=212),
        TerrainFeature("culps-hill",
                       [[648,148],[718,145],[738,198],[712,228],[650,232],[625,195]],
                       closed=True, fill_color=c("#a8c882"), stroke_color=c("#689852"),
                       label="Culp's Hill", label_x=682, label_y=178),
        TerrainFeature("seminary-ridge",
                       [[328,138],[368,192],[378,292],[378,392],[376,492],[368,592],[346,596],[338,492],[336,392],[334,292],[330,192],[320,138]],
                       closed=True, fill_color=c("#9ab872"), stroke_color=c("#6a8852"),
                       label="Seminary Ridge", label_x=295, label_y=388),
        TerrainFeature("little-round-top",
                       [[610,572],[658,570],[672,622],[650,642],[608,638],[592,610]],
                       closed=True, fill_color=c("#a8c882"), stroke_color=c("#689852"),
                       label="Little Round Top", label_x=636, label_y=598),
        TerrainFeature("wheat-field",
                       [[508,528],[578,526],[584,590],[508,592]],
                       closed=True, fill_color=c("#c8b860"), stroke_color=c("#a89840"),
                       label="Wheat Field", label_x=546, label_y=558),
        TerrainFeature("peach-orchard",
                       [[416,480],[482,478],[488,538],[416,540]],
                       closed=True, fill_color=c("#78a858"), stroke_color=c("#589838"),
                       label="Peach Orchard", label_x=450, label_y=506),
        TerrainFeature("emmitsburg-road",
                       [[195,700],[255,620],[325,535],[388,460],[434,388],[464,318],[486,248],[498,185]],
                       stroke_color=c("#c4a077"), line_width=8, label="Emmitsburg Road", label_x=285, label_y=582),
    ],
    sides=[
        Side("union", "Union — Army of the Potomac", c("#1535aa"), c("#0d2268"), units=[
            Unit("union-i-xi",   "I & XI Corps",   18000, 488, 198),
            Unit("union-ii-iii", "II & III Corps", 23000, 528, 438),
            Unit("union-v",      "V Corps",        20000, 618, 568),
            Unit("union-vi",     "VI Corps",       15000, 655, 368),
            Unit("union-cav",    "Cavalry Corps",  10000, 278, 368),
        ]),
        Side("confederate", "Confederate — Army of N. Virginia", c("#909090"), c("#505050"), units=[
            Unit("ewell",      "Ewell's II Corps",     23000, 318, 178),
            Unit("hill",       "Hill's III Corps",     22000, 348, 418),
            Unit("longstreet", "Longstreet's I Corps", 25000, 285, 568),
        ]),
    ],
    phases=[
        Phase("July 1 — Confederate Advantage", "July 1, 1863",
              "Confederate forces overwhelm Union I and XI Corps fighting north and west of town. "
              "Union troops retreat to Cemetery Hill. Lee orders Ewell to take the hill "
              "'if practicable' — Ewell hesitates, and the chance is lost.",
              16000,
              movements=[
                  PhaseMovement("ewell",      450, 195), PhaseMovement("hill",       400, 355),
                  PhaseMovement("union-i-xi", 572, 220), PhaseMovement("union-cav",  368, 260),
              ],
              events=[
                  CasualtyEvent(0.15, "union-cav",  1200, "Buford delays Confederates", 345, 245),
                  CasualtyEvent(0.3,  "union-i-xi", 2000, "I Corps fights north of town", 478, 185),
                  CasualtyEvent(0.45, "ewell",       1500),
                  CasualtyEvent(0.65, "union-i-xi", 3500, "Union retreats to Cemetery Hill!", 560, 205),
              ]),
        Phase("July 2 — Attack on the Flanks", "July 2, 1863 — 4:00 PM–9:00 PM",
              "Longstreet's delayed attack hammers Sickles' III Corps at the Peach Orchard. "
              "Battle rages across Wheat Field and Devil's Den. Col. Chamberlain's 20th Maine "
              "defends Little Round Top with a desperate bayonet charge.",
              18000,
              movements=[
                  PhaseMovement("longstreet",   468, 508), PhaseMovement("ewell",        605, 208),
                  PhaseMovement("union-ii-iii", 468, 488), PhaseMovement("union-v",      638, 586),
              ],
              events=[
                  CasualtyEvent(0.15, "union-ii-iii", 2500, "Sickles' corps caught in open!", 455, 475),
                  CasualtyEvent(0.35, "union-v",       1500, "Hold Little Round Top!", 636, 568),
                  CasualtyEvent(0.55, "union-ii-iii", 2000, "Wheat Field changes hands 6×", 542, 558),
                  CasualtyEvent(0.65, "ewell",         1800),
                  CasualtyEvent(0.75, "union-i-xi",   1000, "Cemetery Hill holds", 650, 195),
              ]),
        Phase("July 3 Morning — Culp's Hill", "July 3, 1863 — 4:00 AM–11:00 AM",
              "Ewell attacks Culp's Hill at dawn with seven hours of intense fighting. "
              "Union forces under Slocum repel every Confederate attempt. "
              "By 11am the Confederates are driven back having gained nothing.",
              12000,
              movements=[
                  PhaseMovement("ewell", 640, 210),
              ],
              events=[
                  CasualtyEvent(0.2,  "ewell",    1200, "Ewell attacks at dawn!", 650, 192),
                  CasualtyEvent(0.65, "ewell",    1500, "Culp's Hill holds!", 700, 185),
                  CasualtyEvent(0.85, "ewell",     800),
              ]),
        Phase("Pickett's Charge", "July 3, 1863 — 1:00 PM–3:00 PM",
              "~12,500 Confederate infantry march in parade order across nearly a mile of open "
              "ground toward the Union center. They advance into devastating artillery and musket "
              "fire. Only ~150 men briefly breach 'the Angle' — the High Water Mark of the Confederacy.",
              18000,
              movements=[
                  PhaseMovement("longstreet", 488, 378), PhaseMovement("hill", 478, 348),
              ],
              events=[
                  CasualtyEvent(0.1,  "longstreet",   800,  "170-gun bombardment begins", 380, 470),
                  CasualtyEvent(0.2,  "union-ii-iii",  600, "Pickett's division advances!", 430, 362),
                  CasualtyEvent(0.35, "longstreet",   2500),
                  CasualtyEvent(0.45, "hill",         2200, "Devastating artillery fire", 415, 328),
                  CasualtyEvent(0.55, "longstreet",   2500, "The High Water Mark!", 556, 358),
                  CasualtyEvent(0.65, "union-ii-iii", 1200),
                  CasualtyEvent(0.7,  "longstreet",   2500, "Confederates repulsed!", 490, 345),
                  CasualtyEvent(0.8,  "hill",         1800),
                  CasualtyEvent(0.9,  "longstreet",   1500),
              ]),
    ],
)

# ─────────────────────────────────────────────────────────────────────────────
# STALINGRAD  1942–43
# ─────────────────────────────────────────────────────────────────────────────
STALINGRAD = Battle(
    id="stalingrad", name="Battle of Stalingrad",
    date="July 17, 1942 – February 2, 1943", location="Stalingrad (Volgograd), USSR",
    description=(
        "The turning point of WWII on the Eastern Front. Hitler ordered the 6th Army to capture "
        "Stalingrad; Stalin ordered it held at all costs — 'Not one step back.' "
        "Chuikov's 62nd Army was ground down to a sliver of the Volga bank. "
        "In November 1942, Operation Uranus encircled 300,000 Axis troops. "
        "The 6th Army surrendered Feb 2, 1943."
    ),
    outcome="Soviet victory. ~800,000 Axis casualties. 91,000 captured including Paulus. "
            "The Red Army never lost strategic initiative on the Eastern Front again.",
    sources=[
        {"name": "National WWII Museum", "url": "https://www.nationalww2museum.org/war/articles/stalingrad-experimentation-adaptation-implementation"},
        {"name": "Britannica", "url": "https://www.britannica.com/event/Battle-of-Stalingrad"},
        {"name": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Battle_of_Stalingrad"},
    ],
    troops_per_dot=500,
    bg_color=c("#7a6e58"),
    terrain=[
        TerrainFeature("volga",
                       [[808,0],[832,0],[842,90],[848,180],[852,270],[848,360],[840,450],[845,540],[852,630],[855,700],[810,700],[808,538],[808,358],[808,178],[808,88]],
                       closed=True, fill_color=c("#2a5ab0"), label="Volga River", label_x=870, label_y=350),
        TerrainFeature("mamayev",
                       [[455,275],[542,272],[558,352],[538,378],[468,378],[448,352]],
                       closed=True, fill_color=c("#9a8a6a"), stroke_color=c("#7a6a4a"),
                       label="Mamayev Kurgan", label_x=500, label_y=295),
        TerrainFeature("factory-tractor",
                       [[558,50],[650,48],[652,105],[558,108]],
                       closed=True, fill_color=c("#7a6a5a"), stroke_color=c("#5a4a3a"),
                       label="Tractor Factory", label_x=604, label_y=70),
        TerrainFeature("factory-barrikady",
                       [[565,108],[658,108],[660,178],[562,180]],
                       closed=True, fill_color=c("#7a6a5a"), stroke_color=c("#5a4a3a"),
                       label="Barrikady Factory", label_x=612, label_y=130),
        TerrainFeature("factory-oktyabr",
                       [[560,178],[652,178],[654,248],[558,250]],
                       closed=True, fill_color=c("#7a6a5a"), stroke_color=c("#5a4a3a"),
                       label="Red October Factory", label_x=605, label_y=200),
        TerrainFeature("city-center",
                       [[432,280],[560,278],[562,460],[430,462]],
                       closed=True, fill_color=c("#8a7a62"), stroke_color=c("#6a5a42"),
                       label="City Centre", label_x=496, label_y=420),
        TerrainFeature("don-bend",
                       [[0,338],[80,332],[160,338],[200,352],[200,420],[160,438],[80,432],[0,438]],
                       closed=True, fill_color=c("#3a6ab8"), label="Don R.", label_x=100, label_y=385),
        TerrainFeature("railway",
                       [[0,185],[250,192],[400,194],[540,196],[680,190],[810,186]],
                       stroke_color=c("#5a5a5a"), line_width=3, label="Railway", label_x=400, label_y=178),
    ],
    sides=[
        Side("german", "German Army Group B", c("#6a6a6a"), c("#303030"), units=[
            Unit("sixth-army",    "6th Army (Paulus)",   200000, 200, 348),
            Unit("fourth-panzer", "4th Panzer Army",     50000,  200, 520),
            Unit("romanian-3rd",  "Romanian 3rd Army",   40000,  148, 148),
            Unit("romanian-4th",  "Romanian 4th Army",   40000,  148, 602),
        ]),
        Side("soviet", "Soviet Red Army", c("#c41e3a"), c("#7a1020"), units=[
            Unit("chuikov",         "62nd Army (Chuikov)",       30000,  720, 348),
            Unit("don-front",       "Don Front (Rokossovsky)",   200000, 75,  98),
            Unit("stalingrad-front","Stalingrad Front",          200000, 75,  648),
            Unit("stavka-reserve",  "Stavka Reserve",            150000, 905, 398),
        ]),
    ],
    phases=[
        Phase("German Advance — Aug–Oct 1942", "Aug–Oct 1942",
              "Germans drive east through the Don steppe. On August 23 the Luftwaffe nearly "
              "levels Stalingrad. The 6th Army grinds through the outskirts. Chuikov's 62nd Army "
              "is squeezed back toward the Volga, supplied only by night ferries under Stuka attack.",
              16000,
              movements=[
                  PhaseMovement("sixth-army",    500, 348),
                  PhaseMovement("fourth-panzer", 480, 520),
                  PhaseMovement("chuikov",       778, 348),
              ],
              events=[
                  CasualtyEvent(0.15, "sixth-army", 12000, "Stalingrad bombed flat — Aug 23", 420, 328),
                  CasualtyEvent(0.3,  "chuikov",     6000, "62nd Army pushed to the Volga", 755, 330),
                  CasualtyEvent(0.45, "sixth-army", 15000),
                  CasualtyEvent(0.7,  "chuikov",     5000),
                  CasualtyEvent(0.85, "sixth-army", 12000, "City in flames!", 500, 330),
              ]),
        Phase("Urban Combat — Oct–Nov 1942", "Oct–Nov 1942",
              "Rattenkrieg — rat war. Floor-by-floor, room-by-room fighting. "
              "Chuikov uses 'hugging tactics' to stay so close Germans cannot bomb. "
              "The Tractor and Barrikady factories change hands multiple times.",
              16000,
              movements=[
                  PhaseMovement("sixth-army",    618, 345),
                  PhaseMovement("fourth-panzer", 585, 520),
                  PhaseMovement("chuikov",       785, 348),
              ],
              events=[
                  CasualtyEvent(0.2,  "sixth-army", 18000, '"Rattenkrieg" — every house a fortress', 558, 318),
                  CasualtyEvent(0.35, "chuikov",     5000),
                  CasualtyEvent(0.5,  "sixth-army", 20000, "Factory district changes hands daily", 600, 150),
                  CasualtyEvent(0.8,  "sixth-army", 15000),
              ]),
        Phase("Operation Uranus — Nov 19–20, 1942", "Nov 19–20, 1942",
              "At 7:30 AM Soviet artillery opens the greatest bombardment to that date. "
              "Rokossovsky's Don Front attacks from the north through the Romanian 3rd Army. "
              "The next day Yeremenko's front attacks from the south. The Romanian flanks collapse within hours.",
              14000,
              movements=[
                  PhaseMovement("don-front",        348, 248),
                  PhaseMovement("stalingrad-front", 348, 548),
                  PhaseMovement("romanian-3rd",     295, 248),
                  PhaseMovement("romanian-4th",     295, 548),
              ],
              events=[
                  CasualtyEvent(0.1,  "don-front",        8000, "Operation Uranus — N. pincer!", 220, 228),
                  CasualtyEvent(0.2,  "romanian-3rd",    18000, "Romanian 3rd Army collapses!", 220, 200),
                  CasualtyEvent(0.35, "stalingrad-front", 8000, "Southern pincer strikes!", 220, 565),
                  CasualtyEvent(0.45, "romanian-4th",    18000, "Romanian 4th Army collapses!", 220, 598),
              ]),
        Phase("Encirclement — Nov 23, 1942", "Nov 23, 1942",
              "Soviet pincers meet at Kalach-on-Don west of Stalingrad. Over 300,000 Axis troops are trapped. "
              "Hitler forbids breakout. The Luftwaffe airlift fails: the army needs 700 tons/day, receives ~100. "
              "Manstein's relief operation 'Winter Storm' stops 50km short.",
              12000,
              movements=[
                  PhaseMovement("don-front",        440, 348),
                  PhaseMovement("stalingrad-front", 440, 448),
              ],
              events=[
                  CasualtyEvent(0.2,  "don-front",  4000, "Pincers meet at Kalach!", 390, 398),
                  CasualtyEvent(0.35, "sixth-army", 5000, "300,000 encircled!", 558, 328),
                  CasualtyEvent(0.65, "sixth-army", 6000, "Airlift fails — men starving", 558, 318),
              ]),
        Phase("Surrender — Jan–Feb 2, 1943", "Jan–Feb 2, 1943",
              "Operation Ring compresses the pocket steadily. The northern pocket surrenders Jan 31. "
              "Paulus — promoted to Field Marshal by Hitler with the hint that no German FM had ever surrendered "
              "— surrenders himself on February 2. Fewer than 6,000 of 91,000 prisoners return to Germany.",
              12000,
              movements=[
                  PhaseMovement("don-front",        565, 348),
                  PhaseMovement("stalingrad-front", 565, 448),
              ],
              events=[
                  CasualtyEvent(0.2,  "sixth-army",    20000, "Operation Ring tightens", 575, 318),
                  CasualtyEvent(0.4,  "sixth-army",    25000),
                  CasualtyEvent(0.55, "fourth-panzer", 10000, "Northern pocket surrenders Jan 31", 575, 305),
                  CasualtyEvent(0.7,  "sixth-army",    30000, "Paulus surrenders Feb 2!", 575, 325),
              ]),
    ],
)

ALL_BATTLES = [THERMOPYLAE, HASTINGS, WATERLOO, GETTYSBURG, STALINGRAD]
