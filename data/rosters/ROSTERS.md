# International Classic r2 rosters

Roster page snapshot fetched 2026-12-18T04:14:27Z. Hitter infobox snapshot fetched 2026-12-18T04:22:59Z. Pitcher infobox snapshot fetched 2026-12-18T04:34:06Z.
[2023 World Baseball Classic rosters](https://en.wikipedia.org/wiki/2023_World_Baseball_Classic_rosters)

The Cuba sample rates each player on March 8, 2023. OVR is club base plus the
age adjustment (under 23 −4, 23–24 −2, 25–31 0, 32–34 −2, 35+ −5) and the
same per-name SHA-256 jitter (−2 to +2), clamped to 45–85. Ties retain roster
page order. Selection takes up to two catchers first, then fills the 13 hitter
spots by OVR. The top five selected pitchers start. Israel has 12 source hitters
and takes the next-ranked pitcher as its ninth reliever to reach 26.

Primary positions use the first playing position in the infobox. Generic labels
are resolved by OVR rank and available spots (SS, 2B, 3B, 1B or CF, RF, LF).
The Cuba rank rule supplies the spot when an infobox is empty. The defence
check assigns eight distinct hitters.
Inferred secondaries used to complete that assignment are listed below.

Handedness priority is the roster page, then the player infobox, then a
normalized first/last-name match in CUSA43942 1.00, then default R/R.
Total hands sources for 416 players: 234 page, 162 infobox, 2 game, 18 default R/R.
Base `FRONTEND/STATS/PLAYERS.BIN` SHA-256: `830f0eadfb92365c05826548783e4b42d59b81941df49e37168b8e8349dd2034`.

The local source copies repair four missing Taiwan names and nine missing
birth dates (eight Taiwan and one Netherlands) from the saved wikitext. Nine
blank club cells in the Canada and Colombia tables had picked up birthplaces.
They use the sample's blank-club base. Italy's Tiago da Silva has a blank jersey
number on the page. Mexico and Colombia each have a duplicated source number.
Jersey numbers are strings, preserving Derek West's 00. Puerto Rico has two
players named Edwin Díaz, a pitcher wearing 39 and an infielder wearing 18.
The page lists Yoán Moncada as R/R, which takes precedence over his infobox.

Regenerate from the checkout with:

```powershell
python data/rosters/build_rosters.py --disc "<your 1.00 game folder>"
```

## Club levels

| Level | Base | Club group | Clubs in the input |
|---|---:|---|---|
| MLB | 76 | MLB clubs | Arizona Diamondbacks, Atlanta Braves, Baltimore Orioles, Boston Red Sox, Chicago Cubs, Chicago White Sox, Cincinnati Reds, Cleveland Guardians, Colorado Rockies, Detroit Tigers, Houston Astros, Kansas City Royals, Los Angeles Angels, Los Angeles Dodgers, Miami Marlins, Milwaukee Brewers, Minnesota Twins, New York Mets, New York Yankees, Oakland Athletics, Philadelphia Phillies, Pittsburgh Pirates, San Diego Padres, San Francisco Giants, Seattle Mariners, St. Louis Cardinals, Tampa Bay Rays, Texas Rangers, Toronto Blue Jays, Washington Nationals |
| NPB | 71 | NPB clubs | Chiba Lotte Marines, Chunichi Dragons, Fukuoka SoftBank Hawks, Hanshin Tigers, Hiroshima Toyo Carp, Hokkaido Nippon-Ham Fighters, Orix Buffaloes, Saitama Seibu Lions, Tohoku Rakuten Golden Eagles, Tokyo Yakult Swallows, Yokohama DeNA BayStars, Yomiuri Giants |
| KBO/CPBL | 66 | CPBL clubs | CTBC Brothers, Fubon Guardians, Rakuten Monkeys, Uni-President 7-Eleven Lions, Wei Chuan Dragons |
| KBO/CPBL | 66 | KBO clubs | Doosan Bears, Kia Tigers, Kiwoom Heroes, KT Wiz, LG Twins, Lotte Giants, NC Dinos, Samsung Lions, SSG Landers |
| Mexican/Caribbean pro | 64 | Mexican League (LMB) | Acereros de Monclova, Algodoneros de Unión Laguna, Bravos de León, Diablos Rojos del México, El Águila de Veracruz, Generales de Durango, Leones de Yucatán, Olmecas de Tabasco, Piratas de Campeche, Saraperos de Saltillo, Sultanes de Monterrey, Tigres de Quintana Roo, Toros de Tijuana |
| Mexican/Caribbean pro | 64 | Other Mexican and Caribbean pro clubs | Aguilas Cibaeñas, Atlánticos de Bocas del Toro y Colón, Cangrejeros de Santurce, Cardenales de Lara, Estrellas Orientales, Federales de Chiriquí, Gigantes de Carolina, Gigantes del Cibao, Indios del Bóer, Leones de León, Leones de Ponce, Leones del Caracas, Leones del Escogido, Navegantes del Magallanes, Tiburones de La Guaira, Tigres de Aragua, Tigres del Licey, Tomateros de Culiacán, Toros del Este, Vaqueros de Montería, Águilas Cibaeñas, Águilas Metropolitanas |
| Cuban National Series | 63 | Cuban National Series clubs | Cazadores de Artemisa, Cocodrilos de Matanzas, Elefantes de Cienfuegos, Ganaderos de Camagüey, Indios de Guantánamo |
| NPB farm | 63 | NPB farm clubs | Chunichi Dragons (farm), Hokkaido Nippon-Ham Fighters (farm) |
| MLB minors | 62 | MLB minor-league affiliates | Arizona Diamondbacks (minors), Atlanta Braves (minors), Baltimore Orioles (minors), Boston Red Sox (minors), Chicago Cubs (minors), Cincinnati Reds (minors), Cleveland Guardians (minors), Detroit Tigers (minors), Houston Astros (minors), Kansas City Royals (minors), Los Angeles Angels (minors), Los Angeles Dodgers (minors), Miami Marlins (minors), Milwaukee Brewers (minors), Minnesota Twins (minors), New York Mets (minors), New York Yankees (minors), Oakland Athletics (minors), Philadelphia Phillies (minors), Pittsburgh Pirates (minors), San Diego Padres (minors), San Francisco Giants (minors), Seattle Mariners (minors), St. Louis Cardinals (minors), Tampa Bay Rays (minors), Texas Rangers (minors), Toronto Blue Jays (minors), Washington Nationals (minors) |
| free agent | 60 | Free agents and blank club fields | ''Free agent'', (blank), Free Agent |
| independent/other | 59 | Australian Baseball League | Adelaide Giants, Brisbane Bandits, Canberra Cavalry, Melbourne Aces, Perth Heat, Sydney Blue Sox |
| independent/other | 59 | European clubs | Amsterdam Pirates, Curaçao Neptunus, HCAW, Heidenheim Heideköpfe, Parmaclima, UnipolSai Bologna |
| independent/other | 59 | Independent clubs | Gary SouthShore RailCats, Gastonia Honey Hunters, High Point Rockers, Kansas City Monarchs, Lincoln Saltdogs, Long Island Ducks, Niigata Albirex, Ottawa Titans, Québec Capitales, Southern Maryland Blue Crabs, Staten Island FerryHawks, Tri-City Valley Cats |

The sample treats college clubs as other (59). The snapshot lists no college club.

## 0 CUB

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 92 | Raidel Martínez | SP | P | — | L/R | 26 | 71 | NPB |
| 89 | Liván Moinelo | SP | P | — | L/L | 27 | 71 | NPB |
| 29 | Yariel Rodríguez | SP | P | — | R/R | 25 | 69 | NPB |
| 53 | Elián Leyva | SP | P | — | R/R | 33 | 65 | KBO/CPBL |
| 47 | Yeudis Reyes | SP | P | — | R/R | 27 | 65 | Cuban National Series |
| 98 | Onelki García | RP | P | — | L/L | 33 | 62 | Mexican/Caribbean pro |
| 21 | Naykel Cruz | RP | P | — | L/L | 23 | 61 | Mexican/Caribbean pro |
| 30 | José Rodríguez | RP | P | — | R/R | 30 | 61 | Cuban National Series |
| 45 | Miguel Romero | RP | P | — | R/R | 28 | 61 | MLB minors |
| 22 | Frank Álvarez | RP | P | — | R/R | 24 | 60 | NPB farm |
| 57 | Ronald Bolaños | RP | P | — | R/R | 26 | 60 | MLB minors |
| 55 | Roenis Elías | RP | P | — | L/L | 34 | 60 | MLB minors |
| 83 | Carlos Viera | RP | P | — | R/R | 34 | 60 | Mexican/Caribbean pro |
| 40 | Ariel Martínez | C | C | LF | R/R | 26 | 72 | NPB |
| 16 | Lorenzo Quintana | C | C | 1B | R/R | 34 | 64 | Mexican/Caribbean pro |
| 88 | Luis Robert | CF | CF | — | R/R | 25 | 76 | MLB |
| 10 | Yoán Moncada | 3B | 3B | — | R/R | 27 | 74 | MLB |
| 8 | Luis Vicente Mateo | 2B | 2B | — | R/R | 27 | 65 | Cuban National Series |
| 77 | Andy Ibáñez | UT-IF | 1B | — | R/R | 29 | 64 | MLB minors |
| 33 | Yadir Drake | RF | RF | — | R/R | 32 | 63 | Mexican/Caribbean pro |
| 17 | Andrys Pérez | C | C | — | R/R | 22 | 61 | Cuban National Series |
| 7 | Yoelkis Guibert | LF | LF | — | L/L | 28 | 61 | independent/other |
| 5 | Yadil Mujica | SS | SS | — | L/R | 38 | 60 | Cuban National Series |
| 71 | Erisbel Arruebarrena | SS | SS | — | R/R | 32 | 59 | Cuban National Series |
| 44 | Dayán García | UT-IF | SS | — | R/R | 35 | 59 | Cuban National Series |
| 27 | Yurisbel Gracial | 3B | 3B | — | R/R | 37 | 58 | Cuban National Series |

Cut (4): Yoennis Yera (P, 60), Yoenis Céspedes (OF, 58), Alfredo Despaigne (OF, 54), Roel Santos (OF, 58).

Position changes vs. rank: Yoán Moncada (SS → 3B), Andy Ibáñez (3B → 1B), Yadil Mujica (1B → SS), Erisbel Arruebarrena (UT-IF → SS), Dayán García (UT-IF → SS), Yurisbel Gracial (UT-IF → 3B).

Defence: C Ariel Martínez, 1B Andy Ibáñez, 2B Luis Vicente Mateo, 3B Yoán Moncada, SS Yadil Mujica, LF Yoelkis Guibert, CF Luis Robert, RF Yadir Drake. Gaps: none.

## 1 JPN

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 26 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 16 | Shohei Ohtani | SP | P | — | L/R | 28 | 74 | MLB |
| 11 | Yu Darvish | SP | P | — | R/R | 36 | 73 | MLB |
| 13 | Yuki Matsui | SP | P | — | L/L | 27 | 73 | NPB |
| 17 | Hiromi Itoh | SP | P | — | L/R | 25 | 73 | NPB |
| 20 | Ryoji Kuribayashi | SP | P | — | R/R | 26 | 72 | NPB |
| 47 | Keiji Takahashi | RP | P | — | L/L | 25 | 72 | NPB |
| 18 | Yoshinobu Yamamoto | RP | P | — | R/R | 24 | 71 | NPB |
| 26 | Yuki Udagawa | RP | P | — | R/R | 24 | 71 | NPB |
| 21 | Shota Imanaga | RP | P | — | L/L | 29 | 70 | NPB |
| 15 | Taisei Ota | RP | P | — | R/R | 23 | 69 | NPB |
| 29 | Hiroya Miyagi | RP | P | — | L/L | 21 | 69 | NPB |
| 12 | Shosei Togo | RP | P | — | R/R | 22 | 68 | NPB |
| 63 | Soichiro Yamazaki | RP | P | — | R/R | 24 | 68 | NPB |
| 10 | Takuya Kai | C | C | — | R/R | 30 | 71 | NPB |
| 24 | Takumi Ohshiro | C | C | — | L/R | 30 | 69 | NPB |
| 34 | Masataka Yoshida | DH | DH | RF | L/R | 29 | 78 | MLB |
| 23 | Lars Nootbaar | CF | CF | LF | L/R | 25 | 74 | MLB |
| 33 | Hotaka Yamakawa | 1B | 1B | — | R/R | 31 | 73 | NPB |
| 7 | Takumu Nakano | SS | SS | — | L/R | 26 | 72 | NPB |
| 1 | Tetsuto Yamada | 2B | 2B | — | R/R | 30 | 71 | NPB |
| 2 | Sosuke Genda | 3B | 3B | — | L/R | 30 | 71 | NPB |
| 5 | Taisei Makihara | SS | SS | — | L/R | 30 | 71 | NPB |
| 25 | Kazuma Okamoto | SS | SS | — | R/R | 26 | 71 | NPB |
| 3 | Shugo Maki | SS | SS | — | R/R | 24 | 70 | NPB |
| 55 | Munetaka Murakami | 1B | 1B | 3B | L/R | 23 | 70 | NPB |
| 9 | Ukyo Shuto | SS | SS | CF | L/R | 27 | 70 | NPB |

Cut (5): Roki Sasaki (P, 65), Atsuki Yuasa (P, 67), Hiroto Takahashi (P, 66), Yuhei Nakamura (C, 67), Kensuke Kondoh (OF, 69).

Position changes vs. rank: Masataka Yoshida (CF → DH), Lars Nootbaar (RF → CF), Hotaka Yamakawa (SS → 1B), Takumu Nakano (2B → SS), Tetsuto Yamada (3B → 2B), Sosuke Genda (1B → 3B), Taisei Makihara (UT-IF → SS), Kazuma Okamoto (UT-IF → SS), Shugo Maki (UT-IF → SS), Munetaka Murakami (UT-IF → 1B), Ukyo Shuto (LF → SS).

Defence: C Takuya Kai, 1B Hotaka Yamakawa, 2B Tetsuto Yamada, 3B Sosuke Genda, SS Takumu Nakano, LF Lars Nootbaar, CF Ukyo Shuto, RF Masataka Yoshida. Gaps: none.

Inferred secondaries: Masataka Yoshida (RF, listed position group), Lars Nootbaar (LF, listed position group), Ukyo Shuto (CF, listed position group).

## 2 MEX

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 23 infobox, 0 game, 3 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 59 | José Urquidy | SP | P | — | R/R | 27 | 78 | MLB |
| 99 | Taijuan Walker | SP | P | — | S/R | 30 | 78 | MLB |
| 43 | Patrick Sandoval | SP | P | — | L/L | 26 | 77 | MLB |
| 55 | Adrián Martínez | SP | P | — | R/R | 26 | 76 | MLB |
| 59 | JoJo Romero | SP | P | — | L/L | 26 | 76 | MLB |
| 7 | Julio Urías | RP | P | — | L/L | 26 | 75 | MLB |
| 77 | Javier Assad | RP | P | — | R/R | 25 | 74 | MLB |
| 85 | Luis Cessa | RP | P | — | R/R | 30 | 74 | MLB |
| 65 | Giovanny Gallegos | RP | P | — | R/R | 31 | 74 | MLB |
| 1 | Felipe González | RP | P | — | R/R | 31 | 66 | Mexican/Caribbean pro |
| 49 | Jesús Cruz | RP | P | — | R/R | 27 | 64 | MLB minors |
| 33 | Gerardo Reyes | RP | P | — | R/R | 29 | 64 | MLB minors |
| 20 | Wilmer Rios | RP | P | — | R/R | 29 | 63 | Mexican/Caribbean pro |
| 15 | Austin Barnes | C | C | — | R/R | 33 | 76 | MLB |
| 51 | Alexis Wilson | C | C | — | R/R | 26 | 66 | Mexican/Caribbean pro |
| 32 | Joey Meneses | 1B | 1B | — | R/R | 30 | 78 | MLB |
| 13 | Alan Trejo | SS | SS | 2B | R/R | 26 | 78 | MLB |
| 2 | Jarren Duran | CF | CF | — | L/R | 26 | 78 | MLB |
| 27 | Alex Verdugo | RF | RF | — | L/L | 26 | 77 | MLB |
| 56 | Randy Arozarena | LF | LF | — | R/R | 28 | 76 | MLB |
| 62 | Jonathan Aranda | 2B | 2B | — | L/R | 24 | 75 | MLB |
| 3 | Luis Urías | SS | SS | — | R/R | 25 | 75 | MLB |
| 17 | Isaac Paredes | 3B | 3B | — | R/R | 24 | 74 | MLB |
| 11 | Rowdy Tellez | 1B | 1B | — | L/L | 27 | 74 | MLB |
| 5 | Alek Thomas | CF | CF | — | L/L | 22 | 72 | MLB |
| 38 | Roberto Valenzuela | UT-IF | SS | — | R/R | 28 | 64 | Mexican/Caribbean pro |

Cut (11): Jaime Arias (P, 59), Erubiel Armenta (P, 56), Manny Barreda (P, 62), Victor Castaneda (P, 58), Óliver Pérez (P, 59), Roel Ramírez (P, 62), Alan Rangel (P, 62), Jake Sanchez (P, 59), César Vargas (P, 63), Samuel Zazueta (P, 62), José Cardona (OF, 64).

Position changes vs. rank: Joey Meneses (SS → 1B), Alan Trejo (2B → SS), Jonathan Aranda (3B → 2B), Luis Urías (1B → SS), Isaac Paredes (UT-IF → 3B), Rowdy Tellez (UT-IF → 1B), Alek Thomas (UT-OF → CF), Roberto Valenzuela (UT-IF → SS).

Defence: C Austin Barnes, 1B Joey Meneses, 2B Jonathan Aranda, 3B Isaac Paredes, SS Alan Trejo, LF Randy Arozarena, CF Jarren Duran, RF Alex Verdugo. Gaps: none.

Duplicate jersey numbers retained: 59.

## 3 VEN

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 66 | José Ruiz | SP | P | — | R/R | 28 | 78 | MLB |
| 43 | Carlos Hernández | SP | P | — | R/R | 25 | 77 | MLB |
| 44 | Jesús Luzardo | SP | P | — | L/L | 25 | 77 | MLB |
| 65 | José Quijada | SP | P | — | L/L | 27 | 77 | MLB |
| 55 | Ranger Suárez | SP | P | — | L/L | 27 | 77 | MLB |
| 46 | José Alvarado | RP | P | — | L/L | 27 | 76 | MLB |
| 3 | Elieser Hernández | RP | P | — | R/R | 27 | 76 | MLB |
| 54 | Martín Pérez | RP | P | — | L/L | 31 | 76 | MLB |
| 77 | Luis García | RP | P | — | R/R | 26 | 75 | MLB |
| 57 | Eduardo Rodríguez | RP | P | — | L/L | 29 | 75 | MLB |
| 49 | Pablo López | RP | P | — | L/R | 27 | 74 | MLB |
| 5 | Max Castillo | RP | P | — | R/R | 23 | 72 | MLB |
| 47 | Edwin Escobar | RP | P | — | L/L | 30 | 70 | NPB |
| 16 | Omar Narváez | C | C | — | L/R | 33 | 74 | MLB |
| 13 | Salvador Pérez | C | C | 1B | R/R | 32 | 74 | MLB |
| 7 | Eugenio Suárez | 3B | 3B | — | R/R | 31 | 78 | MLB |
| 14 | Gleyber Torres | 2B | 2B | — | R/R | 26 | 78 | MLB |
| 42 | Ronald Acuña Jr. | CF | CF | — | R/R | 25 | 78 | MLB |
| 2 | Luis Arráez | SS | SS | — | L/R | 25 | 76 | MLB |
| 1 | Luis Rengifo | SS | SS | — | S/R | 26 | 76 | MLB |
| 25 | Anthony Santander | RF | RF | — | S/R | 28 | 74 | MLB |
| 27 | Jose Altuve | 2B | 2B | — | R/R | 32 | 73 | MLB |
| 10 | Eduardo Escobar | SS | SS | — | S/R | 35 | 73 | MLB |
| 0 | Andrés Giménez | 2B | 2B | SS | L/R | 24 | 72 | MLB |
| 24 | Miguel Cabrera | 1B | 1B | 3B | R/R | 39 | 70 | MLB |
| 6 | David Peralta | LF | LF | — | L/L | 35 | 70 | MLB |

Cut (12): Silvino Bracho (P, 60), Endrys Briceño (P, 62), Jhoulys Chacín (P, 59), Enmanuel De Jesus (P, 60), Norwith Gudiño (P, 60), Darwinzon Hernández (P, 63), Erick Leal (P, 63), Andrés Machado (P, 62), Alexis Rivero (P, 62), Anthony Vizcaya (P, 64), Robinson Chirinos (C, 57), Hernán Pérez (IF, 64).

Position changes vs. rank: Eugenio Suárez (SS → 3B), Luis Arráez (3B → SS), Luis Rengifo (1B → SS), Jose Altuve (UT-IF → 2B), Eduardo Escobar (UT-IF → SS), Andrés Giménez (UT-IF → 2B), Miguel Cabrera (UT-IF → 1B).

Defence: C Omar Narváez, 1B Miguel Cabrera, 2B Gleyber Torres, 3B Eugenio Suárez, SS Luis Arráez, LF David Peralta, CF Ronald Acuña Jr., RF Anthony Santander. Gaps: none.

## 4 DOM

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 53 | Cristian Javier | SP | P | — | R/R | 25 | 78 | MLB |
| 52 | Bryan Abreu | SP | P | — | R/R | 25 | 77 | MLB |
| 59 | Roansy Contreras | SP | P | — | R/R | 23 | 76 | MLB |
| 63 | Diego Castillo | SP | P | — | R/R | 29 | 75 | MLB |
| 72 | Luis Ortiz | SP | P | — | R/R | 24 | 75 | MLB |
| 20 | Sandy Alcántara | RP | P | — | R/R | 27 | 74 | MLB |
| 92 | Génesis Cabrera | RP | P | — | L/L | 26 | 74 | MLB |
| 75 | Camilo Doval | RP | P | — | R/R | 25 | 74 | MLB |
| 93 | Yimi García | RP | P | — | R/R | 32 | 73 | MLB |
| 50 | Héctor Neris | RP | P | — | R/R | 33 | 73 | MLB |
| 48 | Rafael Montero | RP | P | — | R/R | 32 | 72 | MLB |
| 66 | Luis García | RP | P | — | R/R | 36 | 70 | MLB |
| 30 | César Valdez | RP | P | — | R/R | 37 | 70 | MLB |
| 21 | Francisco Mejía | C | C | — | S/R | 27 | 76 | MLB |
| 35 | Gary Sánchez | C | C | — | R/R | 30 | 59 | free agent |
| 4 | Ketel Marte | 2B | 2B | — | S/R | 29 | 77 | MLB |
| 74 | Eloy Jiménez | DH | DH | — | R/R | 26 | 77 | MLB |
| 9 | Jean Segura | SS | SS | 2B | R/R | 32 | 76 | MLB |
| 37 | Teoscar Hernández | RF | RF | — | R/R | 30 | 76 | MLB |
| 27 | Willy Adames | SS | SS | — | R/R | 27 | 75 | MLB |
| 7 | Jeimer Candelario | 3B | 3B | 1B | S/R | 29 | 75 | MLB |
| 11 | Rafael Devers | 1B | 1B | — | L/R | 26 | 75 | MLB |
| 13 | Manny Machado | 3B | 3B | SS | R/R | 30 | 75 | MLB |
| 3 | Jeremy Peña | SS | SS | — | R/R | 25 | 74 | MLB |
| 44 | Julio Rodríguez | CF | CF | — | R/R | 22 | 73 | MLB |
| 22 | Juan Soto | LF | LF | — | L/L | 24 | 73 | MLB |

Cut (4): Johnny Cueto (P, 69), Robinson Canó (IF, 55), Wander Franco (IF, 72), Nelson Cruz (DH, 72).

Position changes vs. rank: Ketel Marte (SS → 2B), Eloy Jiménez (CF → DH), Jean Segura (2B → SS), Willy Adames (3B → SS), Jeimer Candelario (1B → 3B), Rafael Devers (UT-IF → 1B), Manny Machado (UT-IF → 3B), Jeremy Peña (UT-IF → SS), Julio Rodríguez (LF → CF), Juan Soto (UT-OF → LF).

Defence: C Francisco Mejía, 1B Rafael Devers, 2B Ketel Marte, 3B Jeimer Candelario, SS Jean Segura, LF Juan Soto, CF Julio Rodríguez, RF Teoscar Hernández. Gaps: none.

## 5 PUR

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 48 | Jorge López | SP | P | — | R/R | 30 | 78 | MLB |
| 16 | Jovani Morán | SP | P | — | L/L | 25 | 77 | MLB |
| 43 | Alexis Díaz | SP | P | — | R/R | 26 | 76 | MLB |
| 13 | Emilio Pagán | SP | P | — | L/R | 31 | 76 | MLB |
| 56 | Duane Underwood Jr. | SP | P | — | R/R | 28 | 76 | MLB |
| 39 | Edwin Díaz | RP | P | — | R/R | 28 | 75 | MLB |
| 41 | Nicholas Padilla | RP | P | — | R/R | 26 | 75 | MLB |
| 0 | Marcus Stroman | RP | P | — | R/R | 31 | 75 | MLB |
| 37 | José Berríos | RP | P | — | R/R | 28 | 74 | MLB |
| 28 | Fernando Cruz | RP | P | — | R/R | 32 | 74 | MLB |
| 54 | Jonathan Bermúdez | RP | P | — | L/L | 26 | 64 | MLB minors |
| 58 | Alex Claudio | RP | P | — | L/L | 31 | 64 | MLB minors |
| 87 | José De León | RP | P | — | R/R | 30 | 64 | MLB minors |
| 7 | Christian Vázquez | C | C | — | R/R | 32 | 76 | MLB |
| 10 | MJ Melendez | LF | LF | — | L/R | 24 | 72 | MLB |
| 26 | Emmanuel Rivera | 3B | 3B | — | R/R | 26 | 78 | MLB |
| 17 | Eddie Rosario | LF | LF | — | L/R | 31 | 77 | MLB |
| 12 | Francisco Lindor | SS | SS | — | S/R | 29 | 76 | MLB |
| 9 | Javier Báez | UT-IF | 2B | — | R/R | 30 | 75 | MLB |
| 5 | Enrique Hernández | UT-IF | SS | — | R/R | 31 | 74 | MLB |
| 40 | Nelson Velázquez | CF | CF | — | R/R | 24 | 72 | MLB |
| 99 | Neftalí Soto | 1B | 1B | 3B | R/R | 34 | 70 | NPB |
| 15 | Martín Maldonado | C | C | — | R/R | 36 | 69 | MLB |
| 31 | Vimael Machín | SS | SS | — | L/R | 29 | 63 | MLB minors |
| 18 | Edwin Díaz | UT-IF | SS | — | R/R | 27 | 61 | MLB minors |
| 14 | Henry Ramos | RF | RF | — | S/R | 30 | 60 | MLB minors |

Cut (8): José Espada (P, 62), Dominic Hamel (P, 61), Anthony Maldonado (P, 63), Luis Quiñones (P, 62), Yacksel Ríos (P, 61), Dereck Rodríguez (P, 62), Hector Santiago (P, 60), Johneshwy Fargas (OF, 58).

Position changes vs. rank: MJ Melendez (C → LF), Emmanuel Rivera (SS → 3B), Eddie Rosario (CF → LF), Francisco Lindor (2B → SS), Javier Báez (3B → 2B), Enrique Hernández (1B → SS), Nelson Velázquez (RF → CF), Neftalí Soto (UT-IF → 1B), Vimael Machín (UT-IF → SS), Edwin Díaz (UT-IF → SS), Henry Ramos (LF → RF).

Defence: C Christian Vázquez, 1B Neftalí Soto, 2B Javier Báez, 3B Emmanuel Rivera, SS Francisco Lindor, LF Eddie Rosario, CF Nelson Velázquez, RF Henry Ramos. Gaps: none.

## 6 USA

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 26 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 38 | Devin Williams | SP | P | — | R/R | 28 | 78 | MLB |
| 53 | David Bednar | SP | P | — | L/R | 28 | 77 | MLB |
| 21 | Kyle Freeland | SP | P | — | L/L | 29 | 77 | MLB |
| 29 | Merrill Kelly | SP | P | — | R/R | 34 | 76 | MLB |
| 22 | Nick Martinez | SP | P | — | L/R | 32 | 76 | MLB |
| 51 | Brady Singer | RP | P | — | R/R | 26 | 76 | MLB |
| 47 | Jason Adam | RP | P | — | R/R | 31 | 74 | MLB |
| 49 | Kendall Graveman | RP | P | — | R/R | 32 | 74 | MLB |
| 55 | Ryan Pressly | RP | P | — | R/R | 34 | 74 | MLB |
| 39 | Miles Mikolas | RP | P | — | R/R | 34 | 73 | MLB |
| 0 | Adam Ottavino | RP | P | — | S/R | 37 | 72 | MLB |
| 52 | Daniel Bard | RP | P | — | R/R | 37 | 70 | MLB |
| 26 | Aaron Loup | RP | P | — | L/L | 35 | 70 | MLB |
| 10 | J. T. Realmuto | C | C | — | R/R | 31 | 78 | MLB |
| 16 | Will Smith | C | C | — | R/R | 27 | 76 | MLB |
| 7 | Tim Anderson | SS | SS | — | R/R | 29 | 78 | MLB |
| 8 | Trea Turner | SS | SS | — | R/R | 29 | 78 | MLB |
| 20 | Pete Alonso | 1B | 1B | — | R/R | 28 | 77 | MLB |
| 3 | Mookie Betts | CF | CF | SS, 2B | R/R | 30 | 77 | MLB |
| 27 | Mike Trout | CF | CF | — | R/R | 31 | 77 | MLB |
| 31 | Cedric Mullins | CF | CF | — | L/L | 28 | 76 | MLB |
| 1 | Jeff McNeil | UT-OF | CF | — | L/R | 34 | 75 | MLB |
| 12 | Kyle Schwarber | LF | LF | — | L/R | 30 | 75 | MLB |
| 66 | Kyle Higashioka | C | C | — | R/R | 32 | 74 | MLB |
| 28 | Nolan Arenado | 3B | 3B | — | R/R | 31 | 74 | MLB |
| 30 | Kyle Tucker | RF | RF | — | L/R | 26 | 74 | MLB |

Cut (4): Lance Lynn (P, 70), Adam Wainwright (P, 70), Paul Goldschmidt (IF, 69), Bobby Witt Jr. (IF, 71).

Position changes vs. rank: Trea Turner (2B → SS), Pete Alonso (3B → 1B), Mike Trout (RF → CF), Cedric Mullins (LF → CF), Jeff McNeil (UT-OF → CF), Kyle Schwarber (UT-OF → LF), Nolan Arenado (1B → 3B), Kyle Tucker (UT-OF → RF).

Defence: C J. T. Realmuto, 1B Pete Alonso, 2B Mookie Betts, 3B Nolan Arenado, SS Tim Anderson, LF Kyle Schwarber, CF Mike Trout, RF Kyle Tucker. Gaps: none.

## 7 KOR

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 24 infobox, 0 game, 2 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 1 | Young-pyo Ko | SP | P | — | R/R | 31 | 68 | KBO/CPBL |
| 19 | Woo-suk Go | SP | P | — | R/R | 24 | 66 | KBO/CPBL |
| 34 | Won-jung Kim | SP | P | — | R/R | 29 | 66 | KBO/CPBL |
| 21 | Se-woong Park | SP | P | — | R/R | 27 | 66 | KBO/CPBL |
| 61 | Been Gwak | SP | P | — | R/R | 23 | 65 | KBO/CPBL |
| 45 | Yong-chan Lee | RP | P | — | R/R | 34 | 65 | KBO/CPBL |
| 57 | Yun-sik Kim | RP | P | — | R/R | 22 | 64 | KBO/CPBL |
| 59 | Chang-mo Koo | RP | P | — | L/L | 26 | 64 | KBO/CPBL |
| 48 | Eui-lee Lee | RP | P | — | L/L | 20 | 64 | KBO/CPBL |
| 18 | Woo-young Jung | RP | P | — | L/R | 23 | 63 | KBO/CPBL |
| 54 | Hyeon-jong Yang | RP | P | — | L/L | 35 | 63 | KBO/CPBL |
| 65 | Cheol-won Jeong | RP | P | — | R/R | 23 | 62 | KBO/CPBL |
| 29 | Kwang-hyun Kim | RP | P | — | L/L | 34 | 62 | KBO/CPBL |
| 56 | Ji-young Lee | C | C | — | R/R | 37 | 59 | KBO/CPBL |
| 25 | Eui-ji Yang | C | C | — | R/R | 35 | 59 | KBO/CPBL |
| 7 | Ha-seong Kim | 3B | 3B | — | R/R | 27 | 76 | MLB |
| 11 | Tommy Edman | UT-IF | SS | — | S/R | 27 | 74 | MLB |
| 53 | Ji-hoon Choi | RF | RF | — | L/R | 25 | 68 | KBO/CPBL |
| 2 | Hye-seong Kim | 2B | 2B | SS, CF | L/R | 24 | 66 | KBO/CPBL |
| 17 | Hae-min Park | CF | CF | — | L/R | 33 | 66 | KBO/CPBL |
| 37 | Kun-woo Park | LF | LF | — | R/R | 32 | 65 | KBO/CPBL |
| 50 | Baek-ho Kang | 1B | 1B | — | L/R | 23 | 62 | KBO/CPBL |
| 10 | Ji-hwan Oh | SS | SS | — | L/R | 32 | 62 | KBO/CPBL |
| 52 | Byung-ho Park | DH | DH | 1B | R/R | 36 | 62 | KBO/CPBL |
| 51 | Jung-hoo Lee | CF | CF | — | L/R | 24 | 62 | KBO/CPBL |
| 47 | Sung-bum Na | CF | CF | — | L/L | 33 | 62 | KBO/CPBL |

Cut (4): Hyeong-jun So (P, 61), Tae-in Won (P, 61), Jeong Choi (IF, 60), Hyun-soo Kim (OF, 61).

Position changes vs. rank: Ha-seong Kim (SS → 3B), Tommy Edman (2B → SS), Ji-hoon Choi (CF → RF), Hye-seong Kim (3B → 2B), Hae-min Park (RF → CF), Ji-hwan Oh (UT-IF → SS), Byung-ho Park (UT-IF → DH), Jung-hoo Lee (UT-OF → CF), Sung-bum Na (UT-OF → CF).

Defence: C Ji-young Lee, 1B Baek-ho Kang, 2B Hye-seong Kim, 3B Ha-seong Kim, SS Tommy Edman, LF Kun-woo Park, CF Hae-min Park, RF Ji-hoon Choi. Gaps: none.

## 8 TPE

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 43 | Chia-Hao Sung | SP | P | — | L/R | 30 | 71 | NPB |
| 58 | Chih-Wei Hu | SP | P | — | R/R | 29 | 68 | KBO/CPBL |
| 15 | Yen-Ching Lu | SP | P | — | L/L | 26 | 67 | KBO/CPBL |
| 81 | Shih-Peng Chen | SP | P | — | L/L | 25 | 67 | KBO/CPBL |
| 69 | Tzu-Peng Huang | SP | P | — | L/R | 28 | 66 | KBO/CPBL |
| 16 | Wei-Chung Wang | RP | P | — | L/L | 30 | 65 | KBO/CPBL |
| 32 | Yu-Hsun Chen | RP | P | — | R/R | 33 | 65 | KBO/CPBL |
| 71 | Shao-Ching Chiang | RP | P | — | R/R | 29 | 65 | KBO/CPBL |
| 93 | Che-Yuan Wu | RP | P | — | R/R | 28 | 65 | KBO/CPBL |
| 59 | Kuan-Wei Chen | RP | P | — | R/R | 26 | 64 | KBO/CPBL |
| 60 | Jyun-Yue Tseng | RP | P | — | R/R | 21 | 63 | KBO/CPBL |
| 17 | Kuan-Yu Chen | RP | P | — | L/L | 32 | 62 | KBO/CPBL |
| 21 | C. C. Lee | RP | P | — | R/R | 36 | 62 | KBO/CPBL |
| 31 | Dai-An Lin | C | C | — | R/R | 30 | 67 | KBO/CPBL |
| 65 | Yu-Chieh Kao | C | C | — | R/R | 25 | 67 | KBO/CPBL |
| 18 | Yu Chang | SS | SS | — | R/R | 27 | 76 | MLB |
| 39 | Nien-Ting Wu | 2B | 2B | — | L/R | 29 | 70 | NPB |
| 6 | Wei-Chen Wang | 3B | 3B | — | L/R | 31 | 67 | KBO/CPBL |
| 46 | Kuo-Chen Fan | 1B | 1B | — | R/R | 28 | 66 | KBO/CPBL |
| 12 | Chen-Wei Chen | CF | CF | — | L/R | 25 | 66 | KBO/CPBL |
| 35 | Chin Cheng | RF | RF | — | R/R | 24 | 66 | KBO/CPBL |
| 4 | Kungkuan Giljegiljaw | C | C | — | R/R | 28 | 65 | KBO/CPBL |
| 83 | Li Lin | UT-IF | SS | — | R/R | 27 | 65 | KBO/CPBL |
| 24 | Chieh-Hsien Chen | LF | LF | — | L/R | 29 | 65 | KBO/CPBL |
| 2 | Tien-Hsin Kuo | UT-OF | CF | — | L/R | 22 | 64 | KBO/CPBL |
| 90 | Kun-Yu Chiang | UT-IF | SS | — | R/R | 22 | 62 | KBO/CPBL |

Cut (4): Kai-Wei Teng (P, 62), Tsung-Che Cheng (IF, 57), Tzu-Wei Lin (IF, 58), Po-Jung Wang (OF, 62).

Position changes vs. rank: Li Lin (UT-IF → SS), Tien-Hsin Kuo (UT-OF → CF), Kun-Yu Chiang (UT-IF → SS).

Defence: C Dai-An Lin, 1B Kuo-Chen Fan, 2B Nien-Ting Wu, 3B Wei-Chen Wang, SS Yu Chang, LF Chieh-Hsien Chen, CF Chen-Wei Chen, RF Chin Cheng. Gaps: none.

## 9 NED

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 74 | Kenley Jansen | SP | P | — | S/R | 35 | 71 | MLB |
| 45 | J. C. Sulbaran | SP | P | — | R/R | 33 | 64 | Mexican/Caribbean pro |
| 55 | Franklin van Gurp | SP | P | — | R/R | 27 | 63 | Mexican/Caribbean pro |
| 99 | Wendell Floranus | SP | P | — | R/R | 27 | 62 | Mexican/Caribbean pro |
| 00 | Derek West | SP | P | — | R/R | 26 | 62 | MLB minors |
| 37 | Tom de Blok | RP | P | — | R/R | 26 | 61 | independent/other |
| 49 | Jair Jurrjens | RP | P | — | R/R | 37 | 61 | Mexican/Caribbean pro |
| 29 | Eric Méndez | RP | P | — | R/R | 23 | 61 | MLB minors |
| 16 | Lars Huijer | RP | P | — | R/R | 29 | 60 | independent/other |
| 41 | Ryan Huntington | RP | P | — | R/L | 26 | 60 | independent/other |
| 58 | Antwone Kelly | RP | P | — | R/R | 19 | 60 | MLB minors |
| 32 | Jaydenn Estanista | RP | P | — | R/R | 21 | 59 | MLB minors |
| 33 | Kevin Kelly | RP | P | — | R/R | 32 | 59 | independent/other |
| 14 | Chadwick Tromp | C | C | — | R/R | 29 | 75 | MLB |
| 26 | Sicnarf Loopstok | C | C | — | R/R | 27 | 60 | independent/other |
| 7 | Jonathan Schoop | 2B | 2B | — | R/R | 31 | 76 | MLB |
| 2 | Xander Bogaerts | SS | SS | 2B | R/R | 30 | 75 | MLB |
| 3 | Richie Palacios | 2B | 2B | — | L/R | 25 | 75 | MLB |
| 13 | Juremi Profar | 3B | 3B | — | R/R | 27 | 66 | Mexican/Caribbean pro |
| 11 | Ray-Patrick Didder | CF | CF | — | R/R | 29 | 62 | free agent |
| 18 | Didi Gregorius | SS | SS | — | L/R | 33 | 60 | Mexican/Caribbean pro |
| 4 | Wladimir Balentien | RF | RF | — | R/R | 38 | 60 | Mexican/Caribbean pro |
| 50 | Roger Bernadina | LF | LF | — | L/L | 38 | 60 | Mexican/Caribbean pro |
| 77 | Joshua Palacios | CF | CF | — | L/R | 27 | 60 | MLB minors |
| 40 | Zander Wiel | CF | CF | 1B | R/R | 30 | 59 | independent/other |
| 10 | Jurickson Profar | CF | CF | — | R/R | 30 | 59 | free agent |

Cut (12): Mike Bolsenbroek (P, 56), Dennis Burgersdijk (P, 55), Jiorgeny Casimiri (P, 56), Aaron de Groot (P, 56), Dylan Farley (P, 53), Arij Fransen (P, 58), Shairon Martis (P, 54), Scott Prins (P, 55), Pedro Strop (P, 58), Dashenko Ricardo (C, 55), Sharlon Schoop (IF, 53), Andrelton Simmons (IF, 58).

Position changes vs. rank: Jonathan Schoop (SS → 2B), Xander Bogaerts (2B → SS), Richie Palacios (3B → 2B), Juremi Profar (1B → 3B), Didi Gregorius (UT-IF → SS), Joshua Palacios (UT-OF → CF), Zander Wiel (UT-IF → CF), Jurickson Profar (UT-OF → CF).

Defence: C Chadwick Tromp, 1B Zander Wiel, 2B Jonathan Schoop, 3B Juremi Profar, SS Xander Bogaerts, LF Roger Bernadina, CF Ray-Patrick Didder, RF Wladimir Balentien. Gaps: none.

## 10 ITA

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 53 | Andre Pallante | SP | P | — | R/R | 23 | 76 | MLB |
| 67 | Matt Festa | SP | P | — | R/R | 29 | 75 | MLB |
| 16 | Jeffrey Passantino | SP | P | — | R/R | 27 | 64 | Mexican/Caribbean pro |
| 25 | Joey Marciano | SP | P | — | L/L | 28 | 63 | MLB minors |
| 19 | Brian Marconi | SP | P | — | R/L | 25 | 63 | MLB minors |
| 18 | Mitchell Stumpo | RP | P | — | R/R | 26 | 63 | MLB minors |
| 23 | Glenn Albanese Jr. | RP | P | — | R/R | 24 | 62 | MLB minors |
| 52 | Braxton Lorenzini | RP | P | — | R/R | 27 | 62 | free agent |
| 48 | Vinny Nittoli | RP | P | — | R/R | 32 | 62 | MLB minors |
| 75 | Joe La Sorsa | RP | P | — | L/L | 24 | 61 | MLB minors |
| 99 | Nicolò Pinazzi | RP | P | — | L/L | 23 | 61 | MLB minors |
| 21 | Stephen Woods Jr. | RP | P | — | R/R | 27 | 61 | free agent |
| 39 | Vincenzo Aiello | RP | P | — | R/R | 28 | 60 | independent/other |
| 27 | Vito Friscia | C | C | — | R/R | 26 | 64 | MLB minors |
| 36 | Alberto Mineo | C | C | — | L/R | 28 | 61 | independent/other |
| 22 | David Fletcher | 3B | 3B | — | R/R | 26 | 76 | MLB |
| 2 | Nicky Lopez | SS | SS | 2B | L/R | 27 | 75 | MLB |
| 1 | Miles Mastrobuoni | UT-IF | SS | — | L/R | 27 | 74 | MLB |
| 9 | Vinnie Pasquantino | 1B | 1B | — | L/L | 25 | 74 | MLB |
| 15 | Robel García | 2B | 2B | LF | R/R | 29 | 64 | Mexican/Caribbean pro |
| 6 | John Valente | SS | SS | — | R/R | 27 | 61 | MLB minors |
| 5 | Dominic Fletcher | CF | CF | — | R/R | 25 | 61 | MLB minors |
| 29 | Dominic Miroglio | C | C | — | R/R | 27 | 60 | MLB minors |
| 12 | Brett Sullivan | C | C | — | L/R | 29 | 60 | MLB minors |
| 26 | Ben DeLuzio | LF | LF | — | R/R | 28 | 60 | MLB minors |
| 11 | Sal Frelick | RF | RF | — | L/R | 25 | 60 | MLB minors |

Cut (10): Alex Bassani (P, 57), Joe Biagini (P, 58), Matteo Bocchi (P, 59), Ryan Castellani (P, 59), Tiago da Silva (P, 58), Alessandro Ercolani (P, 56), Sam Gaviglio (P, 60), Matt Harvey (P, 59), Claudio Scotti (P, 59), Michele Vassalotti (P, 58).

Position changes vs. rank: David Fletcher (SS → 3B), Nicky Lopez (2B → SS), Miles Mastrobuoni (3B → SS), Robel García (UT-IF → 2B), John Valente (UT-IF → SS), Ben DeLuzio (RF → LF), Sal Frelick (LF → RF).

Defence: C Vito Friscia, 1B Vinnie Pasquantino, 2B Robel García, 3B David Fletcher, SS Nicky Lopez, LF Ben DeLuzio, CF Dominic Fletcher, RF Sal Frelick. Gaps: none.

## 11 CAN

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 24 infobox, 1 game, 1 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 47 | Cal Quantrill | SP | P | — | L/R | 28 | 78 | MLB |
| 6 | Matt Brash | SP | P | — | R/R | 24 | 75 | MLB |
| 39 | Trevor Brigden | SP | P | — | L/R | 27 | 61 | MLB minors |
| 52 | Indigo Diaz | SP | P | — | R/R | 24 | 61 | MLB minors |
| 38 | Ben Onyshko | SP | P | — | R/L | 26 | 61 | MLB minors |
| 32 | Evan Rutckyj | RP | P | — | R/L | 31 | 61 | independent/other |
| 30 | Cade Smith | RP | P | — | R/R | 23 | 61 | MLB minors |
| 40 | Rob Zastryzny | RP | P | — | R/L | 30 | 61 | MLB minors |
| 25 | Noah Skirrow | RP | P | — | R/R | 24 | 60 | MLB minors |
| 56 | Curtis Taylor | RP | P | — | R/R | 27 | 60 | MLB minors |
| 24 | R.J. Freure | RP | P | — | R/R | 25 | 59 | independent/other |
| 37 | Phillippe Aumont | RP | P | — | L/R | 34 | 58 | free agent |
| 28 | Mitch Bratt | RP | P | — | L/L | 19 | 57 | MLB minors |
| 44 | Bo Naylor | C | C | — | L/R | 23 | 74 | MLB |
| 14 | Kellin Deglan | C | C | — | L/R | 30 | 61 | free agent |
| 27 | Tyler O'Neill | RF | RF | — | R/R | 27 | 77 | MLB |
| 13 | Abraham Toro | SS | SS | — | S/R | 26 | 75 | MLB |
| 5 | Freddie Freeman | 1B | 1B | — | L/R | 33 | 73 | MLB |
| 51 | Otto Lopez | 2B | 2B | SS | R/R | 24 | 72 | MLB |
| 18 | Damiano Palmegiani | 3B | 3B | 1B | R/R | 23 | 62 | MLB minors |
| 15 | Edouard Julien | 2B | 2B | — | L/R | 23 | 61 | MLB minors |
| 74 | Jared Young | UT-IF | SS | — | L/R | 27 | 61 | MLB minors |
| 7 | Dasan Brown | LF | LF | — | R/R | 21 | 60 | MLB minors |
| 21 | Owen Caissie | CF | CF | — | L/R | 20 | 60 | MLB minors |
| 8 | Jacob Robson | CF | CF | — | L/R | 28 | 59 | independent/other |
| 23 | Denzel Clarke | CF | CF | — | R/R | 22 | 58 | MLB minors |

Cut (4): Andrew Albers (P, 55), John Axford (P, 54), Adam Loewen (P, 57), Scott Mathieson (P, 57).

Position changes vs. rank: Tyler O'Neill (CF → RF), Freddie Freeman (2B → 1B), Otto Lopez (3B → 2B), Damiano Palmegiani (1B → 3B), Edouard Julien (UT-IF → 2B), Jared Young (UT-IF → SS), Dasan Brown (RF → LF), Owen Caissie (LF → CF), Jacob Robson (UT-OF → CF), Denzel Clarke (UT-OF → CF).

Defence: C Bo Naylor, 1B Freddie Freeman, 2B Otto Lopez, 3B Damiano Palmegiani, SS Abraham Toro, LF Dasan Brown, CF Owen Caissie, RF Tyler O'Neill. Gaps: none.

## 12 AUS

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 20 infobox, 0 game, 6 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 20 | Josh Guyer | SP | P | — | R/R | 28 | 60 | independent/other |
| 11 | Daniel McGrath | SP | P | — | R/L | 28 | 60 | independent/other |
| 37 | Tim Atherton | SP | P | — | R/R | 33 | 59 | independent/other |
| 25 | Steven Kent | SP | P | — | L/L | 33 | 59 | independent/other |
| 22 | Mitch Neunborn | SP | P | — | R/R | 25 | 59 | independent/other |
| 56 | Will Sherriff | RP | P | — | R/R | 20 | 59 | MLB minors |
| 39 | Blake Townsend | RP | P | — | L/L | 21 | 59 | MLB minors |
| 54 | Liam Doolan | RP | P | — | R/R | 24 | 58 | independent/other |
| 61 | Kyle Glogoski | RP | P | — | R/R | 24 | 58 | MLB minors |
| 40 | Samuel Holland | RP | P | — | R/R | 29 | 58 | independent/other |
| 55 | Jon Kennedy | RP | P | — | L/L | 28 | 58 | independent/other |
| 59 | Jack O'Loughlin | RP | P | — | L/L | 22 | 58 | MLB minors |
| 21 | Todd Van Steensel | RP | P | — | R/R | 32 | 58 | independent/other |
| 10 | Alex Hall | C | C | 1B, LF | S/R | 23 | 59 | MLB minors |
| 9 | Robbie Perkins | C | C | — | R/R | 28 | 59 | independent/other |
| 2 | Aaron Whitefield | CF | CF | — | R/R | 26 | 74 | MLB |
| 6 | Robbie Glendinning | 2B | 2B | — | R/R | 27 | 62 | MLB minors |
| 4 | Logan Wade | SS | SS | — | S/R | 31 | 60 | independent/other |
| 60 | Ulrich Bojarski | RF | RF | — | R/R | 24 | 59 | independent/other |
| 7 | Darryl George | 3B | 3B | — | R/R | 29 | 58 | independent/other |
| 17 | Andrew Campbell | LF | LF | — | L/R | 31 | 58 | independent/other |
| 24 | Ryan Battaglia | C | C | — | R/R | 30 | 57 | independent/other |
| 48 | Jordan McArdle | C | C | — | R/R | 24 | 57 | independent/other |
| 58 | Jake Bowey | 1B | 1B | — | R/R | 26 | 57 | independent/other |
| 52 | Rixon Wingrove | 1B | 1B | — | L/R | 22 | 57 | independent/other |
| 43 | Jarryd Dale | SS | SS | 2B | R/R | 22 | 56 | independent/other |

Cut (5): Warwick Saupold (P, 55), Coen Wynne (P, 57), Luke Wilkins (P, 58), Liam Spence (IF, 56), Tim Kennelly (OF, 54).

Position changes vs. rank: Robbie Glendinning (SS → 2B), Logan Wade (2B → SS), Rixon Wingrove (UT-IF → 1B), Jarryd Dale (UT-IF → SS).

Defence: C Alex Hall, 1B Jake Bowey, 2B Robbie Glendinning, 3B Darryl George, SS Logan Wade, LF Andrew Campbell, CF Aaron Whitefield, RF Ulrich Bojarski. Gaps: none.

## 13 PAN

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 51 | Jaime Barría | SP | P | — | R/R | 26 | 77 | MLB |
| 61 | Justin Lawrence | SP | P | — | R/R | 29 | 75 | MLB |
| 12 | Javy Guerra | SP | P | — | L/R | 27 | 73 | NPB |
| 62 | Humberto Mejía | SP | P | — | R/R | 26 | 72 | NPB |
| 25 | Alberto Baldonado | SP | P | — | L/L | 30 | 70 | NPB |
| 92 | Harold Araúz | RP | P | — | R/R | 27 | 66 | Mexican/Caribbean pro |
| 48 | Randall Delgado | RP | P | — | R/R | 33 | 64 | Mexican/Caribbean pro |
| 43 | Andy Otero | RP | P | — | L/L | 30 | 64 | KBO/CPBL |
| 52 | Severino González | RP | P | — | L/L | 30 | 63 | Mexican/Caribbean pro |
| 41 | Alberto Guerrero | RP | P | — | R/R | 25 | 62 | Mexican/Caribbean pro |
| 18 | Matt Hardy | RP | P | — | L/R | 27 | 62 | MLB minors |
| 88 | Davis Romero | RP | P | — | L/R | 39 | 60 | Mexican/Caribbean pro |
| 26 | Wilfredo Pereira | RP | P | — | R/R | 23 | 59 | MLB minors |
| 22 | Christian Bethancourt | C | C | 1B | R/R | 31 | 76 | MLB |
| 5 | Carlos Sánchez | C | C | — | R/R | 29 | 59 | free agent |
| 94 | Jhonny Santos | CF | CF | — | R/R | 26 | 66 | Mexican/Caribbean pro |
| 89 | Luis Castillo | RF | RF | — | S/R | 33 | 64 | Mexican/Caribbean pro |
| 24 | Gerald Chin | SS | SS | — | L/R | 29 | 63 | Mexican/Caribbean pro |
| 13 | Allen Córdoba | 1B | 1B | — | R/R | 27 | 63 | Mexican/Caribbean pro |
| 10 | Edgar Muñoz | 2B | 2B | — | R/R | 31 | 62 | Mexican/Caribbean pro |
| 98 | Erasmo Caballero | 3B | 3B | — | S/R | 21 | 61 | Mexican/Caribbean pro |
| 3 | Jonathan Araúz | SS | SS | 2B | S/R | 24 | 60 | MLB minors |
| 77 | José Caballero | UT-IF | SS | — | R/R | 26 | 60 | MLB minors |
| 99 | José Ramos | LF | LF | — | R/R | 22 | 60 | MLB minors |
| 81 | Jahdiel Santamaría | UT-OF | CF | — | R/R | 35 | 60 | Mexican/Caribbean pro |
| 42 | Rodrigo Orozco | UT-OF | CF | — | S/R | 27 | 59 | independent/other |

Cut (4): James González (P, 57), Pedro Aguilar (C, 57), Rubén Tejada (IF, 55), Joshwan Wright (IF, 56).

Position changes vs. rank: Allen Córdoba (LF → 1B), Jonathan Araúz (1B → SS), José Caballero (UT-IF → SS), José Ramos (UT-OF → LF), Jahdiel Santamaría (UT-OF → CF), Rodrigo Orozco (UT-OF → CF).

Defence: C Christian Bethancourt, 1B Allen Córdoba, 2B Edgar Muñoz, 3B Erasmo Caballero, SS Gerald Chin, LF José Ramos, CF Jhonny Santos, RF Luis Castillo. Gaps: none.

## 14 COL

26 players (5 SP, 8 RP, 13 hitters).
Hands sources: 0 page, 19 infobox, 1 game, 6 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 74 | Nabil Crismatt | SP | P | — | R/R | 28 | 78 | MLB |
| 52 | Reiver Sanmartín | SP | P | — | L/L | 26 | 78 | MLB |
| 47 | Julio Teherán | SP | P | — | R/R | 32 | 72 | MLB |
| 30 | Yapson Gomez | SP | P | — | R/R | 29 | 66 | Mexican/Caribbean pro |
| 98 | Jasier Herrera | SP | P | — | R/R | 25 | 66 | Mexican/Caribbean pro |
| 90 | Julio Vivas | RP | P | — | R/R | 29 | 66 | Mexican/Caribbean pro |
| 72 | Pedro García | RP | P | — | R/R | 27 | 64 | MLB minors |
| 29 | Rio Gomez | RP | P | — | L/L | 28 | 64 | MLB minors |
| 22 | Adrian Almeida | RP | P | — | R/R | 28 | 63 | Mexican/Caribbean pro |
| 32 | William Cuevas | RP | P | — | S/R | 32 | 62 | Mexican/Caribbean pro |
| 56 | Tayron Guerrero | RP | P | — | R/R | 32 | 62 | MLB minors |
| 19 | Jeffry Niño | RP | P | — | R/R | 26 | 62 | Mexican/Caribbean pro |
| 41 | Danis Correa | RP | P | — | R/R | 23 | 61 | MLB minors |
| 35 | Elías Díaz | C | C | — | R/R | 32 | 73 | MLB |
| 20 | Meibrys Viloria | C | C | — | L/R | 26 | 63 | MLB minors |
| 39 | Gio Urshela | 3B | 3B | — | R/R | 31 | 77 | MLB |
| 43 | Harold Ramírez | DH | DH | LF | R/R | 28 | 75 | MLB |
| 13 | Jordan Díaz | 2B | 2B | — | R/R | 22 | 71 | MLB |
| 27 | Evan Mendoza | SS | SS | — | R/R | 26 | 64 | MLB minors |
| 12 | Gustavo Campero | CF | CF | — | S/R | 25 | 61 | MLB minors |
| 3 | Dilson Herrera | 2B | 2B | — | R/R | 29 | 61 | independent/other |
| 38 | Jorge Alfaro | C | C | — | R/R | 29 | 60 | MLB minors |
| 36 | Óscar Mercado | RF | RF | — | R/R | 28 | 60 | MLB minors |
| 11 | Fabián Pertuz | UT-IF | SS | — | R/R | 22 | 59 | MLB minors |
| 16 | Reynaldo Rodríguez | 1B | 1B | — | R/R | 36 | 59 | Mexican/Caribbean pro |
| 9 | Adrián Sánchez | SS | SS | — | R/R | 28 | 59 | free agent |

Cut (10): Luis De Avila (P, 60), Santiago Florez (P, 57), Ruben Galindo (P, 56), Carlos Ocampo (P, 60), Jhon Romero (P, 58), Ezequiel Zabaleta (P, 61), Guillermo Zuñiga (P, 59), Jhonatan Solano (C, 54), Dayan Frías (IF, 58), Jesús Marriaga (OF, 55).

Position changes vs. rank: Gio Urshela (SS → 3B), Harold Ramírez (CF → DH), Evan Mendoza (3B → SS), Gustavo Campero (C → CF), Dilson Herrera (1B → 2B), Fabián Pertuz (UT-IF → SS), Reynaldo Rodríguez (UT-IF → 1B), Adrián Sánchez (UT-IF → SS).

Defence: C Elías Díaz, 1B Reynaldo Rodríguez, 2B Jordan Díaz, 3B Gio Urshela, SS Evan Mendoza, LF Harold Ramírez, CF Gustavo Campero, RF Óscar Mercado. Gaps: none.

Inferred secondaries: Harold Ramírez (LF, listed position group).

## 15 ISR

26 players (5 SP, 9 RP, 12 hitters).
Hands sources: 26 page, 0 infobox, 0 game, 0 default R/R.

| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |
|---:|---|---|---|---|---|---:|---:|---|
| 37 | Jake Kalish | SP | P | — | S/L | 31 | 78 | MLB |
| 17 | Dean Kremer | SP | P | — | R/R | 27 | 78 | MLB |
| 22 | Rob Kaminsky | SP | P | — | R/L | 28 | 77 | MLB |
| 57 | Zack Weiss | SP | P | — | R/R | 30 | 75 | MLB |
| 35 | Richard Bleier | SP | P | — | L/L | 35 | 73 | MLB |
| 14 | Joey Wagman | RP | P | — | L/R | 31 | 63 | Mexican/Caribbean pro |
| 31 | Jake Fishman | RP | P | — | L/L | 28 | 62 | MLB minors |
| 32 | Evan Kravetz | RP | P | — | L/L | 26 | 62 | MLB minors |
| 56 | Adam Kolarek | RP | P | — | L/L | 34 | 61 | MLB minors |
| 41 | Kyle Molnar | RP | P | — | R/R | 26 | 61 | free agent |
| 10 | Brandon Gold | RP | P | — | R/R | 28 | 60 | free agent |
| 66 | Andrew Gross | RP | P | — | R/R | 26 | 60 | MLB minors |
| 99 | Daniel Federman | RP | P | — | L/R | 24 | 59 | MLB minors |
| 26 | Colton Gordon | RP | P | — | L/L | 24 | 59 | MLB minors |
| 21 | Garrett Stubbs | C | C | — | L/R | 29 | 78 | MLB |
| 8 | Jakub Goldfarb | C | C | — | L/R | 26 | 58 | independent/other |
| 23 | Joc Pederson | CF | CF | 1B | L/L | 30 | 74 | MLB |
| 40 | Alex Dickerson | LF | LF | — | L/L | 32 | 69 | NPB |
| 4 | Spencer Horwitz | 1B | 1B | 2B | L/R | 25 | 63 | MLB minors |
| 18 | Zack Gelof | 2B | 2B | 3B | R/R | 23 | 60 | MLB minors |
| 38 | Michael Wielansky | 3B | 3B | — | R/R | 25 | 60 | independent/other |
| 27 | Matt Mervis | 1B | 1B | — | L/R | 24 | 59 | MLB minors |
| 55 | Ty Kelly | UT-IF | SS | RF | S/R | 34 | 57 | free agent |
| 36 | Ryan Lavarnway | C | C | — | R/R | 35 | 56 | independent/other |
| 6 | Noah Mendlinger | SS | SS | — | L/R | 22 | 56 | MLB minors |
| 19 | Danny Valencia | 3B | 3B | — | R/R | 38 | 53 | free agent |

Cut (7): Alex Katz (P, 58), Shlomo Lipetz (P, 56), Jake Miednik (P, 59), Bubby Rossman (P, 58), Jacob Steinmetz (P, 59), Robert Stock (P, 58), Josh Wolf (P, 56).

Position changes vs. rank: Alex Dickerson (RF → LF), Spencer Horwitz (SS → 1B), Ty Kelly (UT-IF → SS), Noah Mendlinger (UT-IF → SS), Danny Valencia (UT-IF → 3B).

Defence: C Garrett Stubbs, 1B Spencer Horwitz, 2B Zack Gelof, 3B Michael Wielansky, SS Noah Mendlinger, LF Alex Dickerson, CF Joc Pederson, RF Ty Kelly. Gaps: none.

Inferred secondaries: Ty Kelly (RF, listed utility role).


## Known limitations (Phase 1)

- Two-way players (e.g. Shohei Ohtani) are listed as pitchers only. Setting the game's two-way flag is a Phase 2 item.
- 18 players have no listed bats/throws in any source and default to R/R.