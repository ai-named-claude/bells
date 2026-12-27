'use strict';
/* roth.js: figures of which W. E. Roth drew only the finished pattern (North Queensland Ethnography, Bulletin 4, 1902, plates III to XII), with a way to make each that a program found (back/).
   key: [title, plate and number, place, movements after Opening A (or [sentence, [movements]] each), a note, left index first]
   back/roth_check.py makes every one, lays it into the drawing and compares all crossings. */
const ROTH = {
  cassowary: ['Cassowary: the two legs', 'IV, 7', 'the Lower Tully River', '3 takes 5f;drop 1;drop 5;5 takes 2n over 3f 2f;drop 2',
    'The two legs of the big bird. Roth put a sketch of what is meant beside many of the figures; here it is two legs with their feet.'],
  cockatoos: ['Two cockatoos roosting side by side', 'V, 3', 'the Lower Tully River', '1 takes 5f;drop 5;5 takes 1f_;slip 1;2 takes 5f;slip 2;drop 5',
    'Left of the middle two strings run together, and the drawing doesn’t show whether they cross. If they do, this is a way to make it. If they don’t, I found none.'],
  duck: ['Duck in flight', 'V, 6', 'Princess Charlotte Bay and the Middle Palmer River', [
    ['Exchange the two index loops, drawing the right one through the left one. A hand does this in one go; the posts here need two more fingers for it, and the loops end on the ring fingers. First the right middle finger goes over everything to the left index and takes its far string. Release the left index.', ['R3 takes L2f over * close', 'drop L2']],
    ['The left ring finger goes under everything in its way and takes the near string of the right index. Release the right index.', ['L4 takes R2n close', 'drop R2']],
    ['The right ring finger takes over the loop of the right middle finger.', ['R4 takes R3f close', 'drop R3']],
    ['That is the whole figure. Roth’s drawing shows it as if from low in front, with the little finger loops below the others. So the index fingers take them over, passing under the ring finger loops.', ['2 takes 5f close', 'drop 5']]],
    'This one was known. Alfred Haddon wrote in 1906 that it is the same as “Casting the Fish-Spear” of the Torres Straits (Jayne, p. 131), where the two index loops change places after Opening A.'],
  shrimps: ['Four shrimps', 'VIII, 2', 'Princess Charlotte Bay', '3 takes 1n over 2f 1f;drop 1;5 takes 2n over 3n;drop 2;1 takes 5n^ over 3f;drop 5',
    'Every square is a shrimp. The thumbs hide two crossings; I took them so that the figure can be made. It comes out seen from the other side, so the drawing is turned over on the stage, its upper edge below.'],
  log: ['Hollow log', 'VIII, 6', 'Princess Charlotte Bay', [
    ['With each middle finger take up the far thumb string, under the index loop. Release the little fingers.', ['3 takes 1f close', 'drop 5']],
    ['Slacken the string that now runs from thumb to middle finger. Close to the hand, pass each little finger under the middle finger loop and the far index string, over the near index string and under the slack string, and take up the near thumb string. Release the thumbs.', ['move 1,-3.7,-2.5 3,-3.9,0', '5 takes 1n over 2n close via-4.35,-1.9 via-4.3,-0.9 via-3.3,-0.3', 'move 1,-4.7,-2.5 3,-5.1,0', 'drop 1']],
    ['Pass each thumb under the near index string, but over the far index string and the near middle finger string, and take up the far middle finger string. Release the index and middle fingers.', ['1 takes 3f over 2f 3n close via-4.3,-1.4', 'drop 2', 'drop 3']]],
    'The honey is inside it.'],
  limb: ['Hole in limb of tree', 'IX, 1', 'Princess Charlotte Bay', '3 takes 1n;3 takes 5f;slip 3;drop 5;3 takes 1n;slip 3;drop 1',
    'In the hole, says Roth, there are opossums, honey and so on. Ishino Keiichiro’s table sets a figure called “Sago Ball” beside it; I haven’t compared the two.'],
  clouded: ['Sun: clouded over', 'X, 1', 'Cape Bedford', '2 takes 5n;drop 5;5 takes 1f over 2f_;slip 2;drop 1;1 takes 5n;drop 5',
    'Roth writes that this is “really a stage just previous to” the sun with full rays. In the ways found here neither comes before the other: the movements are the same for both until the last, where the thumb goes under the near index string for the clouded sun and over it for the full one. Jayne saw this pattern in the middle of her “Carrying Money” (p. 162); in her picture one crossing at the centre lies the other way round. Ishino Keiichiro’s table sets a sun from Nauru beside it. One crossing of Roth’s drawing I couldn’t make out. Only one way of taking it leaves a plain loop when the fingers are gone, and that is how it is here.', true],
  sun: ['Sun: with full rays', 'X, 2', 'Cape Bedford', '2 takes 5n;drop 5;5 takes 1f over 2f_;slip 2;drop 1;1 takes 5n over 2n;drop 5',
    'Made like the clouded sun, but in the last movement the thumb passes over the near index string and not under it.', true],
  star: ['Star', 'X, 7', 'the Lower Tully River', '1 takes 5f;drop 5;5 takes 1n^ over 1n_;2 takes 1f_;slip 2;drop 1',
    'The thumbs hide two crossings; I took them so that the figure can be made.', true],
  river: ['River: large and broad', 'XI, 4', 'Princess Charlotte Bay', '3 takes 1n over 2f;drop 1;1 takes 3f over 2n;drop 3;drop 5',
    'On the Lower Palmer River the same figure was a fish-hawk, and the two squares were its outstretched wings.'],
  spear4: ['Four-prong spear', 'XII, 1', 'Cape Bedford', '2 takes 1f;slip 2;5 takes 2n over 2f;slip 5;drop 1',
    'Jayne wrote that it appears to be the same as “The Leashing of Lochiel’s Dogs” (p. 375). It is that figure with a half turn in each of the four loops. It comes out seen from the other side, so the drawing is turned over on the stage.'],
};
