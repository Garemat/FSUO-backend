# Open questions for the designer

Found while moving the game out of the PDFs and the HTML prototype (v0.21). Nothing here stops the app working. Answer any of them by telling your AI assistant, and it will update the data and remove the entry.

## Missing information

The app shows these as "not printed". `python3 scripts/build.py --check --gaps` lists every one.

1. **Weapon class and range: 66 units.** Only the expansion units and most of the original USA and MEC units have one. Focused Fire, two-part activations and the Rangefinder Lens depend on it.
2. **Ammo: 68 units.** The same units, plus the USA and MEC medics.
3. **Army passives: 7 factions.** Only USA and MEC have wording. Finland's cards mention an army-wide "Sisu" rule that is not in any document supplied.
4. **MEC Regional Guard:** grenade type is still "pending".
5. **USA 44th Medical Brigade, "Protected by the Team":** the text only says to keep the existing passive, without saying what it does.
6. **Command Orders:** the rules describe how Orders work, but no list of the actual Orders was supplied, so the app cannot show them.
7. **UK and Russia mission roles:** which units count as ENG, REC, MED, OBS, SUP and CMD for specialist tasks.

## Contradictions

| Topic | What disagrees | What the app uses |
|---|---|---|
| Urban Specialist passives | The E24 roster PDF has the old objective passives (Shock Momentum and so on); the 2.5 master replaces all nine with Shock Effects | 2.5 Shock Effects |
| Expansion unit equipment slots | E24 roster says 2; 2.5 master says 1 | 1 |
| Secondary deck | Pages 1, 11 and 165 say 26 cards (11 and 165 with a 6 VP maximum); pages 7, 12, 97 and 98 say 27 cards and 12 VP | 27 cards, 12 VP |
| Deployment depth | Pages 154 and 165 say 4 inches; pages 10, 155, 156 and 166 say 8 | 8 inches |
| Main Event deck size | Page 142 says 16 Main and 4 Desperate cards; page 144 says 27 and 9 | 27 and 9 |
| Blast size | P-02 and P-03 say 3-inch radius; pages 90 and 91 say 3-inch diameter | 3-inch diameter |
| MEC Veteran Infantry OE | Roster says 3; its card note says another recap has 4 | 3 |
| Medical range, MEC "Sector Aid" | Gives 2 inches as a benefit, but 2 inches is already the normal range | Printed text, unchanged |

## Worth a decision

1. **Missions 3, 8 and 14:** objectives must be at least 2 inches clear of deployment zones, but objectives A and C on these diagonal maps are only 1 inch from the 8-inch zones. The coordinates look like they date from 4-inch zones.
2. **175-point games:** is the Command Element also free? The app assumes yes.
3. **"No duplicate units":** the HTML prototype let players add the same unit twice. The app does not.
4. **Primary scoring:** the prototype mentions a provisional "5–2–1" score and neutralisation rewards, and the Denied Control card needs them, but no document explains them.
5. **Expanded Equipment Pack:** "increase printed consumable capacity by two" could mean ammo, grenades or supply, so the app leaves it for players to track.
6. **Two units with nothing unique:** Norway's Rifle Section and Finland's Karelian Rifle Section have no ability of their own. Intentional?

## Before publishing

The factions use the names of real, serving military units (75th Ranger Regiment, 2 PARA, Spetsnaz and others). Some armed forces protect their names and emblems. This is worth checking before the app or game is sold.
