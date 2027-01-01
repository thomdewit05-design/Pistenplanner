"""Tijdlijst van "One perfect day": beeld (promo-paper.py) en geluid (promo-paper-music.py) lezen dezelfde seconden. 120 bpm, 12 standen per seconde, dus een tel = 6 standen."""
DUR = 22.; TAP = 1.; PIN = (0., -1.1); F0 = 2.0                                               # de speld, en het vouwen van de berg (links naar rechts)
RT = (3.5, 3.75, 4.25)                                       # stroken papier: blauw, rood, naar huis
TREE = 4.0                                                   # twaalf groepjes bomen, elke 1/8 s
LT = (4.5, 5.25)                                             # liftmasten, elke 1/8 s
HT = dict(hotel=5.0, hut=5.5, dorp=(5.75, 6.0, 6.25, 6.5))   # huisjes klappen open; het dak valt .33 s later
SUN_T = 6.75; PT = (7.0, 7.5, 8.0, 8.5, 9.0); THR_T = (7.0, 7.25, 7.5, 8.0, 8.5, 9.0)          # zon, spelden, draad
OUT = 8.95; TRIP = ((9.5, 10.0), (10.0, 11.25), (11.25, 13.0), (13.75, 14.75), (14.75, 16.25), (16.25, 17.0)); LUNCH = (13.1, 13.75)       # poppetje: naar de lift, omhoog, blauw, omhoog, rood, naar huis
DAY = (6.75, 17.0); EVE = (15.8, 17.6); WIN = 17.0; MOON = 17.75; FOLD = 20.5; FULL = 8.6     # licht, raampjes, maan, dichtvouwen
