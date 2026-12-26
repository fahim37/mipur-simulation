// What kind of place it is: who walks there and what drives there. Outside these areas everything is as in Mirpur (peds.js MIX, cars.js MAIN, LANE, PARK).
// Only the shares differ, never how many vehicles there are: cars.js counts them as ever.
const AREAS = [
  // Gulshan, Banani: offices and embassies. Private cars, few rickshaws on the avenue and some in the side streets, no easy-bikes
  { box: [3300, 5260, 500, 3450], flow: 0.85, /* cars are longer than rickshaws: fewer of them, or the crossings lock */ people: { office: 27, man_shirt: 24, man_tee: 14, woman_kurti: 14, woman_salwar: 9, woman_sari: 4, woman_burqa: 3, man_panjabi: 5, old_man: 4, labourer: 3, puller: 2 },
    main: { sedan: 34, suv: 12, cng: 20, motorbike: 22, rickshaw: 4, bus: 4, micro: 8, pickup: 3, truck: 1, bicycle: 2, ambulance: 0.5, police: 1.2, sports: 2.5 }, lane: { sedan: 25, rickshaw: 20, motorbike: 15, cng: 11, suv: 7, bicycle: 5, micro: 3, pickup: 2 }, park: { sedan: 22, suv: 9, motorbike: 9, cng: 6, micro: 5, rickshaw: 5, sports: 3, pickup: 2 } },
  // Shahbag, the university, Nilkhet: students, rickshaws, bicycles, their old double-deckers
  { box: [1550, 3150, 7560, 8950], people: { man_tee: 29, man_shirt: 17, woman_kurti: 19, woman_salwar: 17, man_panjabi: 6, woman_sari: 4, woman_burqa: 4, puller: 4, office: 3, old_man: 2, labourer: 2, tea_seller: 2 }, idle: 0.4,
    main: { rickshaw: 29, motorbike: 19, cng: 18, sedan: 14, bus: 5, doubledecker: 2.2, bicycle: 7, micro: 4, van: 2, suv: 2, pickup: 1.5, ambulance: 0.8, police: 1 }, lane: { rickshaw: 45, motorbike: 15, bicycle: 15, cng: 8, sedan: 6, van: 4 }, park: { rickshaw: 20, motorbike: 14, bicycle: 7, cng: 6, sedan: 6, van: 3, micro: 2 } },
  // Farmgate and Karwan Bazar: buses, legunas, office people and porters; no rickshaws to speak of on the avenue
  { box: [1880, 2840, 5000, 6800], people: { man_shirt: 25, man_tee: 17, office: 14, labourer: 10, woman_salwar: 13, woman_burqa: 7, woman_kurti: 6, woman_sari: 5, man_panjabi: 7, old_man: 4, puller: 3, tea_seller: 1 },
    main: { sedan: 21, cng: 23, motorbike: 20, bus: 11, doubledecker: 2, leguna: 7, micro: 7, suv: 4, rickshaw: 6, pickup: 4, truck: 2, bicycle: 2, ambulance: 0.8, police: 1.5, van: 1 }, lane: { rickshaw: 34, van: 15, motorbike: 14, cng: 10, sedan: 9, pickup: 5, bicycle: 7, micro: 2 }, park: { van: 12, rickshaw: 10, pickup: 8, motorbike: 11, sedan: 8, cng: 7, micro: 3, truck: 1 } },
  // Pragati Sarani with the mall: buses in a row, families
  { box: [5000, 6000, -1500, 1900], people: { man_shirt: 20, man_tee: 18, woman_salwar: 16, woman_kurti: 12, office: 9, woman_burqa: 8, woman_sari: 6, man_panjabi: 6, old_man: 3, labourer: 3, puller: 3, tea_seller: 1 },
    main: { sedan: 21, cng: 22, motorbike: 18, bus: 11, doubledecker: 1.5, leguna: 4, micro: 7, suv: 5, rickshaw: 9, pickup: 4, truck: 2, bicycle: 2, ambulance: 0.5, police: 1, sports: 2 } },
];
/** Places with a crowd on foot: x, z, radius, how much more people than elsewhere, share of hawkers (1 = as at Mirpur 10). The vehicles do not ask here: no more of them, no slower. */
const CROWDS = [[2110, 5400, 60, 1.24, 1], [2489, 6317, 60, 1.15, 0.6], [5358, -620, 45, 1.24, 0.8], [2745, 8225, 50, 1.24, 0.7], [2720, 7730, 55, 1.2, 0.7], [1650, 8190, 55, 1.24, 1], [4640, 1335, 60, 1.05, 0.15], [4897, 2930, 65, 1.1, 0.25]];
export const area = (x, z) => { for (const a of AREAS) { const b = a.box; if (x > b[0] && x < b[1] && z > b[2] && z < b[3]) return a; } return null; };
export const crowded = (x, z) => { for (const h of CROWDS) if ((h[0] - x) ** 2 + (h[1] - z) ** 2 < (h[2] + 70) ** 2) return h; return null; };
/** Adds the shares up once, with what this game has: f(shares) makes the table. */
export const share = (a, what, f) => { const k = '_' + what; return a[what] ? (a[k] ??= f(a[what])) : null; };
