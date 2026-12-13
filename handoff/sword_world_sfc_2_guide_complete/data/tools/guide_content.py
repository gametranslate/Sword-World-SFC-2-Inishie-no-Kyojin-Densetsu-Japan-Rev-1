"""Editorial route. Scenario numbers follow Take It!; record IDs identify English ROM evidence.
Each paragraph is a separate player action. Decisions name the point at which paths diverge.
"""
CHAPTERS = [
("A knight beneath Oran", "Oran • underground ruins • harbor", [
"Ask for work at the Ancient Kingdom's Gate Inn or the Home Sweet Home Inn. Take the ruins job. Look for the passage out of the excavation and speak to Arvel about Lord Norn before leaving.",
"Back in Oran, question the Thieves' Guild about One-Way Ticket. Find the smuggler in the slums and press for the meeting place. Follow the lead to the abandoned house and deal with the assassins.",
"Follow the summons to the royal palace. Arvel's commission takes the party west to Palmar along the Freeman's Road."], "U00A2C0 U00A2D1 M000_000 M000_004 M000_005 M0CA_007 M009_015 M009_016"),
("The stolen cargo", "Freeman's Road • bandits' caves", [
"Speak to the traveler whose goods were taken. At the fork, search the right-hand cave for his cargo. Return what you find to the waiting man.",
"Go back to the other branch before resuming the journey. Search beyond the first cache for the Cyclops Statuette. The return messages distinguish the statuette from the ordinary cargo."], "M000_00E M000_010 M000_012 M000_013 M065_014"),
("Crossing the Siril River", "River village • central island • Siril Gorge", [
"Speak to the village elder about the broken bridge. For the spirit's request, take the route the elder shows you to the island. Speak to Undine at the Altar of the Pact before going upstream.",
"Return to the elder for the Water Talisman. In the gorge, lower the movement speed under Options at the slippery climb. Approach the waterfall with the talisman to ask passage.",
"Bring the consecrated Mana Crystal back to the island and place it in the altar. Talk to the elder again. A party in a hurry can ask the boatman north of the village for a crossing."], "M0DB_002 M0DB_004 M0DB_005 M000_01A M00C_020 M000_01C M0DE_001 M0DE_002"),
("The missing circus animals", "Green Roof Inn • circus tent • hills", [
"Visit the village, question the guests at the Green Roof Inn and the performers in the tent, then return to the inn. The innkeeper will tell you when the ringmaster is looking for you.",
"Accept his request, collect the animals in the cave and bring them back. Return to the hills for the escaped dog. Follow it to the abandoned house instead of searching the same cave again.",
"Circle the interior and examine the central wall. Beyond the concealed entrance, deal with the fairy and release its captive."], "U00A42E M001_002 M001_003 M0E0_000 M0E9_000"),
("The village in the mist", "Woodland road • burial mound", [
"Investigate the mist with a priest who can turn undead or a bard who can perform Requiem. Listen to the villagers, deal with the harpy, and accept the offer to stay overnight.",
"Speak to Elbart near the mound and hear the harpy handler's account. Choose persuasion when Elbart confronts you. Use Turn Undead or perform Requiem for the spirits. Requiem takes four rounds of uninterrupted playing."], "M001_007 M001_008 M001_009 M001_00C M0F3_00A U03BF3F"),
("The island mine", "Elemia • Whale on the Hill Inn • island mine", [
"Ask the innkeeper about work and meet the Artisans' Guild representative upstairs. Hear Yard's account before taking the boat to the mine.",
"Search the workings for the Blob. After the fight, the danger follows the group outside. Use Sense Aura on the suspects to tell a Thing from the person it imitates. Report back in Elemia."], "U00A35E M001_010 M001_011 M105_003 M00F_026 M07E_004 M068_002"),
("Murders at the Silver Fox", "Elemia • Silver Fox Inn", [
"Talk to the innkeeper, make room for Parmia if asked, and spend the night. When a death is reported, question everyone before heading upstairs.",
"Repeat the interviews after each new victim. In the basement, examine the rug to uncover the stairway. Descend to confront the specter behind the killings."], "U00A36D M069_003 M010_027 M002_001 M002_002 M10F_009"),
("The switched consignments", "Elemia • guild warehouses • Gordon's mansion", [
"Follow the merchant outside the inn. Hear the Smiths' Guild and Leatherworkers' Guild, hear Nalman's claim, and take the investigation. Question the Carters' Guild and recruit Chit when offered.",
"Check the warehouse, report back to your client and keep watch after dark. Follow the intruders through the front and question the carriers after the fight.",
"The testimony points to Gordon. Search the back-left side of his mansion for the hidden entrance and confront him."], "M002_005 M002_006 M002_007 M002_009 M002_00A M084_00B M118_000 M011_025"),
("Lunand's route into Zain", "Border fork • ancient roadworks", [
"At the closed border, accept Lunand's offer to take this route. Head east from the clearing to the ruins. Leave the road-building golem to the west until you learn its password.",
"Search the fallen adventurers for the Null-Magic Orb. Investigate the pedestal and read the plaque in the ruins. Return west with the command that stops the golem, then look for the path leading north."], "M002_00F M078_04A M06A_013 M06A_016 M06A_01A M002_010 M07B_018"),
("The medicine route into Zain", "Border fork • Elemia • Sero", [
"Decline Lunand's offer to pursue the other approach. Return to the Whale on the Hill Inn and ask about medicine. Head for Sero and help Land on the way.",
"When the mandrakes take him, search below his house and defeat their leader. Take the medicine to the border. If the guards still refuse entry, follow the southern byroad."], "M002_00F M06B_000 M085_005 M085_00D M078_041"),
("Talva's investigation", "Zain • woodcutters' settlement • Fleeting Dream Inn", [
"Ask around at the inn until the guards intervene. Accept Talva's help, question the woodcutters and search the nearby cave. Fight the giant and its handler and keep the ring as evidence.",
"Choose to keep helping Talva. Follow the weapons lead from the inn to the dealer and Sigurd. Tail Sigurd, listen outside the house, then search inside when he leaves.",
"Deal with the men who return and confront Sigurd for the letter. Take the evidence to Count Larnos. At the confrontation you can identify who wore the ring."], "M086_000 M003_009 M003_00A M003_00B M003_00C M003_017 M003_014 M003_016"),
("The missing shepherd", "Outside Zain • pasture • western woods", [
"Offer to help the boy with the sheep. Make a circuit of the pasture and drive off the wolves, then return to Dicton near the entrance.",
"If Abby is missing, retrace your steps toward the bleating in the western woods. Follow the sound and protect Abby when the werewolf appears."], "M003_01D M015_009 M087_003 M087_005 M087_006"),
("A gift for Merry Bell", "Zain • Joshua's house • Linked Stones", [
"Ask about work at the Fleeting Dream Inn. Intervene outside Joshua's house, follow Merry Bell when she leaves the room, and hear both sides. Stay overnight and listen to Joshua.",
"Ask the elder's daughter where the troublemakers went. Search the old ruins, rescue Merry Bell and take her home.",
"Use the map of seven plants at the Linked Stones. Bring the pigments back to Joshua to finish his gift."], "M004_003 M004_004 M004_006 M004_007 M004_009 M004_00B M016_000"),
("Defending the northern cave", "Road to Romarl • ruined village • northern cave", [
"Inspect the ruined settlement and warn the neighboring village. Speak to its elder, go north and hear the Hecatoncheires before deciding who threatens the village.",
"Carry news between the cave and the village. Set defenses where the prompts appear. The bridge, unstable passage, loose rocks and far bank offer different ambush positions.",
"Use the teleporters to narrow the attackers' route. Block either the southeastern or southwestern teleporter, then return to the Hecatoncheires for the confrontation with Gesena and the giant. Check on the villagers afterward."], "M004_010 M004_012 M004_017 M004_018 M004_019 M004_01A M004_01F M017_00C M017_02E"),
("Muzzle's shopping list", "Romarl • Red Armor Inn • black market", [
"Ask the innkeeper for work, then listen to Muzzle's requests before spending his money. A suitable basket includes the Long Spear, Smoked Fish, Pearl Necklace and Everlasting Bouquet. Investigate the fight in the narrow upper-left alley for the Wedding Ring.",
"Hand the purchases to Muzzle. If you receive the voucher, take it to Nateira's Shop and buy the Satyr's Horn. The Unicorn Horn beside it has a very different price.",
"After someone approaches you outside, return to Nateira for an explanation. Move between the stall and the market as events change, then investigate the trouble in the upper-left corner."], "U00A389 M004_026 M004_029 M004_02C M004_02D M004_02E M004_02F M004_030 M004_031 G019A25"),
("The captive in the arena", "Romarl • arena • cells", [
"Before leaving Romarl, follow the captive giant to the arena. Speak to the receptionist about the cells and offer the bribe. Visit Earthcleaver between bouts and help heal his wounds.",
"Enter Kazack's bracket to avoid confronting Earthcleaver yourself. After the semifinal, return to the cells and wait. Intervene when someone tries to enter his cell.",
"Win the tournament. At the prize audience, demand the giant's freedom if you want to help him. Save before deciding whether to part ways with Parmia and visit Dudent."], "M005_003 M005_005 M005_009 M005_00A M005_00D M005_00E M005_00F M06E_023"),
("Songs of Dudent", "Denderga • Tsunzem • Roimon", [
"On the Dudent detour, help the traveler attacked by bandits. Approach the guards as Earthcleaver's friends. Ask about the abducted elder and take the rescue job before searching the cave east of the village.",
"Speak to the old men separately. The real elder is hard of hearing. Slow the message speed before speaking to the old man in the northeast room.",
"Bring the elder home. Ask the elders of Denderga, Tsunzem and Roimon for their verses and keep their clues together for Sunset Canyon."], "M171_003 M005_014 M170_004 M01A_01F M174_005 M174_00C M175_000 M176_001"),
("The sword in Sunset Canyon", "Dudent • Sunset Canyon • sealed chamber", [
"Follow the three songs to the canyon. Examine the cliff edge for a concealed path. Where the Bloody Petals resemble a red waterfall, stand back and throw a lit torch to uncover the entrance.",
"Explore the labyrinth, pass the false blade and find the chamber with the giant mummy. If it wakes as you enter and pull the sword, reconsider what triggers it.",
"Use the elder's ring to draw the real Regal Blade toward you from outside the room. The rusted blade is a decoy."], "U00A580 M070_001 M070_002 M070_00B M01B_031 M005_01C M005_01B"),
("The herbalist's errand", "Reid • hills • abandoned house", [
"Stay at the inn in Reid. Jean gives you a written list. Collect Autumn Crocus, Medick, French Marigold and Belladonna in the nearby hills.",
"Return to Jean, then ask around the inn and inspect his room. Follow the map to the abandoned house at night. Prepare before entering and decide how to handle the former assassins when the truth comes out."], "M006_001 M006_005 M006_00E M006_00F M006_010 M006_011 M006_012 M006_00A M01C_01F"),
("Possession in the catacombs", "Beldyne • Prison Inn • underground cemetery", [
"Enter the Prison Inn and investigate the catacombs. When the specters possess your companions, return to the inn for help.",
"Choose replacement adventurers there. Go back to the deepest chamber, hear what binds the spirits to the road, and tell them what became of it. Stay ready for Gesena after the conversation."], "U00A3B9 M071_001 M071_00A M01D_021"),
("The pact beneath the baths", "Zarn • public baths • dwarven settlement", [
"When the checkpoint delays you, visit the public baths. Follow the scream, fight the demon and descend through the opening to the dwarves' settlement.",
"Free the resident guarded by a demon and look in the cave east of town for the contract. Bring the evidence back to Godo. Simply burning the paper will not release someone who still wants the pact.",
"Return to the settlement, question the household and follow Teem. Prepare for the demon behind the deception."], "M187_002 M006_018 M006_019 M006_01B M01E_023 M18D_003 M194_002 M196_003"),
("Recovering the royal letter", "Drecknoor • Thieves' Guild • sewer", [
"After the theft, ask the Thieves' Guild about the boy. Follow his story into the sewer. Examine the rats, search the rubbish and catch the cat. Keep it with you at the blockage.",
"Continue past the monster, speak to the mage and question the boy again. Buy the informant's lead and inspect Zank's house.",
"Leave toward Palmar to intercept Zank. Check the message confirming recovery of the royal letter before continuing."], "M007_000 M007_001 M007_002 M007_003 M073_00A M197_009 M007_005"),
("The village at the end of the road", "Palmar • marsh • lizardmen's settlement", [
"Find the village elder and ask about Palmar's legacy. What he asks of the party depends on the journey with Parmia and the Dudent detour. If he sends you onward, follow that instruction.",
"On the marsh route, go west to find the lizardmen. Hear their elder before attacking. Take the mirror from the settlement for the fight against Humbaba in the western woods.",
"Report the result to the lizardmen, then return to Palmar's elder."], "M007_00A M020_00C M020_000 M075_004"),
("The manticore beneath Drecknoor", "Drecknoor • guild ruins", [
"On the return journey, follow the contact in Drecknoor to the Thieves' Guild. Search the underground rooms for the sources that sustain the manticore.",
"Purify each patch of Tainted Earth. Where you can carry a sample out, expose it to sunlight. Return to the manticore after dealing with all three sites and fight it again."], "M007_011 M007_012 M007_013 M007_014 M007_015 M074_000"),
("Scouting the giants", "Reid • southeastern mountains • guilds", [
"Scout the giants southeast of Reid before committing the party. The scouting menu lets you keep looking or finish. In town, use the Mercenaries' Guild to hire help according to the force you saw.",
"Return to the mountains to rescue the captives. Go to the Mages' Guild afterward and leave a letter for Balen in Oran. The Mercenaries' Guild handles the return of the hired troops."], "M008_000 M008_001 M1A6_001 M075_002 M008_002 M008_003 M022_015"),
("Audience with the Gentle Giant", "Dudent • mountain paths", [
"Speak to Earthcleaver about the kidnapped villagers. Climb the mountain to the Gentle Giant. When questioned, explain the impending sacrifice and why the intervention matters to the people of Dudent.",
"Listen through the audience before leaving. The sword and its awakening are handled here on the route where Earthcleaver supplies the weapon. Rejoin the others for the march on the palace."], "M076_005 M076_00C M008_007 M008_008 M008_009 M008_00A M008_00B M008_00C"),
("The Fallen Giant", "Palace • elemental labyrinth • final audience", [
"After the fall into the labyrinth, seek out the elemental giants and collect their orbs. Read the murals. Wind and water make a storm, while earth and fire explain the volcano. Use matching pedestals and take reusable orbs back when a passage allows it.",
"Work through storm and wind, darkness, volcano and flame, the ice spirit, ice, lava and finally the waterfall. Search the dark chamber for the Darkness Orb. At the waterfall, weaken the current and ask Undine for air before attempting the crossing.",
"Back in the palace, let Balen examine the magic circle. Prepare the Regal Blade before confronting the Fallen Giant. The spirit survives the fall of its body. Use the enchanted sword for the second phase. The two epilogues follow Arvel's decision about the journal."], "M077_009 M024_00C M077_00C M024_01E M008_019 M024_02B M024_02C M008_01B M024_03D M008_021 M026_002 M027_002"),
]
# Shared IDs keep the same decision synchronized across the walkthrough and choices page.
DECISIONS = {
3: ("The ferry or the altar", "Before paying the boatman, finish the island and waterfall errand if you want the river spirit's reward.", "M000_019 M0DB_005 M000_01E"),
5: ("A way to put the dead to rest", "Check the party's skills before investigating the mist. The villagers specifically name Turn Undead and the bard's Requiem.", "M001_007 M0F3_00A"),
9: ("Two routes at the border", "Save before answering Lunand. Accept to follow the ancient roadworks. Decline and return to Elemia for the medicine route in scenario 10.", "M002_00F M06A_014 M085_005"),
11: ("Leaving Talva", "After the cave, choose Keep Helping Talva to investigate the arms shipments. Leave Zain is the other answer on the same menu.", "M003_00A M003_00B"),
16: ("Prize money or Earthcleaver", "At the arena audience, demand Earthcleaver's freedom for the Dudent friendship route. The cash award is 10,000 Gamel. Keep a save before this audience and the subsequent decision about Parmia.", "M005_00D M005_00E M005_00F M171_003"),
17: ("Learn the three verses", "After rescuing the elder, hear the elders in all three villages before returning to the main road. Their verses describe the route to the sword.", "M174_00C M175_000 M176_001 M01B_008"),
27: ("Arvel's two epilogues", "The Dudent detour and the direct journey with Parmia lead to different accounts of Arvel's future. The script confirms both endings. The route association is reported by players. The exact flag combination has not been replayed on v0.23.", "M025_003 M026_002 M027_002"),
}
