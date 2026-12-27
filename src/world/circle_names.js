// EVERY name and lettering of the streets round Road 7, Road 8 and Road 33, in one list, to be exchanged here and nowhere else.
// All names are invented. id, pic: the street picture the board was placed after (docs/streetview, not in the repository), house and side: wall as in circle_data.js, x: metres from the left end of the wall as seen from the street, y: lower edge, z: metres in front of the wall, w and h: size.
// bn: big line, en: small line, more: third line. look: colours and drawing (LOOK in circle_signs.js). at: [x, z, nx, nz] instead of house and side for boards that hang on no house.
import { place, RUN } from './base_data.js';
/** At s, t of the base: boards that look to the main road, boards that look to the strip. */
const GB = (s, t) => [...place(s, t), -RUN.uz, RUN.ux], GS = (s, t) => [...place(s, t), RUN.uz, -RUN.ux];
export const NAMES = [
  // the flying ground at Kalshi (field_club.js): over the gate, on the hangar, on the hut
  { id: 'flyclub', at: [1125.5, -1852.2, 0, 1], x: 0, y: 4.62, z: 0.12, w: 7, h: 1.25, look: 'sky', bn: 'কালশী উড়াল ক্লাব', en: 'KALSHI FLYING CLUB' },
  { id: 'flyhangar', at: [1112.98, -1906.71, 0.8647, -0.5023], x: 0, y: 5.6, z: 0.3, w: 8, h: 1.2, look: 'sky', bn: 'কালশী উড়াল ক্লাব', en: 'KALSHI FLYING CLUB' },
  { id: 'flyhut', at: [1118.67, -1890.83, 0.8647, -0.5023], x: 0, y: 2.62, z: 0.1, w: 3.2, h: 0.62, look: 'linen', bn: 'ক্লাবঘর • চা • নাস্তা', en: '' },
  // the invented base (base_site.js): over the gate, on the guard hut, the hangar, the tower, the canteen, the parade ground, the old jet
  { id: 'basegate', at: GB(303, 196.6), x: -5, y: 4.7, z: 0.14, w: 10, h: 1.5, look: 'green', bn: 'কালবৈশাখী বিমান ঘাঁটি', en: 'KALBOISHAKHI AIR BASE' },
  { id: 'basehut', at: GB(311.6, 202.62), x: -1.55, y: 2.36, z: 0.03, w: 3.1, h: 0.62, look: 'yellowbig', bn: 'থামুন! না থামলে টা টা', en: '' },
  { id: 'basehangar', at: GS(180, 93.7), x: -4.2, y: 6.15, z: 0.06, w: 8.4, h: 1.0, look: 'white', bn: 'জেট ধরা নিষেধ (চাবি ভিতরে)', en: '' },
  { id: 'basetower', at: GS(262, 67.3), x: -2.2, y: 6.4, z: 0.05, w: 4.4, h: 0.95, look: 'white', bn: 'কন্ট্রোল টাওয়ার', en: 'দুপুর ২টা থেকে ৪টা: ঘুম' },
  { id: 'basetea', at: GS(342, 166.5), x: -3.4, y: 2.62, z: 0.12, w: 6.8, h: 0.8, look: 'red', bn: 'ক্যান্টিন: চা আছে, চিনি নাই', en: '' },
  { id: 'basedrill', at: GS(354, 148.4), x: -3, y: 1.9, z: 0.1, w: 6, h: 1.1, look: 'green', bn: 'ডানে ঘোর! আরেক ডানে!', en: 'লুঙ্গি পরে প্যারেড নিষেধ' },
  { id: 'baseold', at: GB(291.5, 226.2), x: -1.9, y: 0.7, z: 0.08, w: 3.8, h: 0.9, look: 'white', bn: 'তেল শেষ, তাই খুঁটিতে', en: '' },
  // the bus station at Kalshi (depot.js): over the way out, one board per platform, the booth
  { id: 'busdepot', at: [760.60, -1652.22, -0.1761, -0.9844], x: -4.95, y: 5.32, z: 0.13, w: 9.9, h: 1.5, look: 'sky', bn: 'কালশী বাসস্ট্যান্ড', en: 'KALSHI BUS STATION' },
  { id: 'busbay0', at: [750.79, -1649.42, -0.1761, -0.9844], x: -1.24, y: 3.46, z: 0.05, w: 2.48, h: 0.48, look: 'sky', bn: 'লোকাল বাস', en: '' },
  { id: 'busbay1', at: [758.47, -1650.80, -0.1761, -0.9844], x: -1.24, y: 3.46, z: 0.05, w: 2.48, h: 0.48, look: 'orangebig', bn: 'প্রিমিয়াম কোচ', en: '' },
  { id: 'busbay2', at: [766.15, -1652.17, -0.1761, -0.9844], x: -1.24, y: 3.46, z: 0.05, w: 2.48, h: 0.48, look: 'linen', bn: 'নগর দোতলা', en: '' },
  { id: 'busbooth', at: [751.23, -1631.95, -0.1761, -0.9844], x: -1.2, y: 2.08, z: 0.05, w: 2.4, h: 0.5, look: 'cream', bn: 'টিকেট', en: '' },
  // Road 8 and the crossing with the east road
  { id: 'general-store', pic: 'crossing h260, h352', house: '692.7,-2014.4', side: 's', x: 4.55, y: 2.62, z: 1.02, w: 2.95, h: 0.78, look: 'ginger', bn: 'মায়ের আঁচল স্টোর', en: 'MAYER ACHOL GENERAL STORE' },
  { id: 'general-store-corner', pic: 'crossing h260, h352', house: '692.7,-2014.4', side: 'e', x: -0.75, y: 2.62, z: 1.02, w: 2.7, h: 0.78, look: 'ginger', bn: 'মায়ের আঁচল স্টোর', en: 'চাল • ডাল • তেল • আদা' },
  { id: 'general-store-cream', pic: 'east-2020-w', house: '692.7,-2014.4', side: 'e', x: 2.0, y: 2.66, z: 0.98, w: 2.1, h: 0.5, look: 'cream', bn: 'আঁচল ট্রেডার্স', en: 'ACHOL TRADERS' },
  { id: 'digital-shop', pic: 'east-2020-e', house: '713.8,-2019.3', side: 'w', x: 5.0, y: 3.02, z: 1.06, w: 3.4, h: 0.85, look: 'lemon', bn: 'এক ক্লিক কম্পিউটার', en: 'EK CLICK COMPUTER • ছবি • ফটোকপি • ফরম পূরণ' },
  { id: 'digital-shop-strip', pic: 'east-2020-e', house: '713.8,-2019.3', side: 'w', x: 4.9, y: 2.5, z: 1.12, w: 3.6, h: 0.5, look: 'pink', bn: 'টাকা পাঠাই, টাকা তুলি', en: 'TAKA PATHAI • MONEY POINT' },
  { id: 'red-letters', pic: 'east-2020-e', house: '713.8,-2019.3', side: 'w', x: 8.7, y: 2.68, z: 0.27, w: 3.2, h: 0.42, look: 'redonlime', bn: 'শান্তি জেনারেল হাউস', en: '' },
  { id: 'corner-grocery', pic: 'crossing h80', house: '715.5,-1994.5', side: 'n', x: 0.2, y: 3.0, z: 1.18, w: 3.7, h: 2.0, look: 'shampoo', bn: 'ঝলমল শ্যাম্পু', en: 'JHOLMOL SHAMPOO', more: 'চুলে ঢেউ, মনে ঢেউ' },
  { id: 'corner-grocery-name', pic: 'crossing h80', house: '715.5,-1994.5', side: 'n', x: 3.94, y: 3.0, z: 1.18, w: 2.4, h: 2.0, look: 'greywhite', bn: 'দুই ভাই ট্রেডার্স', en: 'DUI BHAI TRADERS', more: 'রোড ৮, মোড়ের দোকান' },
  { id: 'corner-grocery-strip', pic: 'crossing h80', house: '715.5,-1994.5', side: 'n', x: 0.3, y: 2.36, z: 0.94, w: 5.9, h: 0.34, look: 'pink', bn: 'রিচার্জ • ঠান্ডা পানি • চিপস • বাকি নাই', en: '' },
  { id: 'corner-grocery-side', pic: 'crossing h200', house: '715.5,-1994.5', side: 'w', x: 0.2, y: 2.75, z: 1.05, w: 4.2, h: 1.0, look: 'teal', bn: 'ঝলমল শ্যাম্পু', en: 'JHOLMOL • এক মিনিটে ঝলমল' },
  { id: 'blue-shop', pic: 'east-1987-e', house: '715.5,-1994.5', side: 'w', x: 7.5, y: 2.56, z: 0.6, w: 5.0, h: 0.46, look: 'blueold', bn: 'ঝর্ণা লন্ড্রি', en: 'JHORNA LAUNDRY' },
  { id: 'banner-yellow', pic: 'r8-s-650', house: '650.8,-1982.7', side: 'n', x: 1.3, y: 3.55, z: 0.98, w: 3.9, h: 0.95, look: 'banner', bn: 'বেসিক কম্পিউটার কোর্স', en: 'BASIC COMPUTER COURSE • ভর্তি চলছে', more: 'তিন মাস, দুই আঙুলে টাইপিং' },
  { id: 'training-board', pic: 'r8-n-722', house: '725.9,-2020.5', side: 's', x: 0.5, y: 4.5, z: 1.42, w: 3.0, h: 0.95, look: 'violet', bn: 'সুঁই সুতা সেলাই শিক্ষা', en: 'SUI SUTA SEWING SCHOOL' },
  { id: 'house-name-655', pic: 'r8-n-650', house: '655.6,-2003.5', side: 's', x: 1.0, y: 2.78, z: 0.98, w: 2.4, h: 0.3, look: 'plate', bn: 'বকুলতলা', en: '' },
  { id: 'house-name-674', pic: 'r8-s-672', house: '674,-1986.9', side: 'n', x: 0.8, y: 4.95, z: 0.98, w: 2.2, h: 0.4, look: 'carved', bn: 'চাঁদের হাসি', en: '' },
  { id: 'builders-board', pic: 'r8-n-745', at: [742.95, -2017.66, 0.22, 0.976], x: -2.2, y: 2.4, z: 0.12, w: 4.4, h: 1.85, look: 'builder', bn: 'আকাশ ছোঁয়া বিল্ডার্স', en: 'AKASH CHHOWA BUILDERS', more: 'জমি আছে? কথা আছে!' },
  // the east road
  { id: 'barber', pic: 'east-2040-s', house: '690.8,-2028.2', side: 'e', x: 0.95, y: 2.58, z: 0.3, w: 5.4, h: 0.46, look: 'barber', bn: 'কাঁচি কথা সেলুন', en: 'KACHI KOTHA BARBERS • চুল কাটি, গল্প ফ্রি' },
  { id: 'hardware', pic: 'east-2040-s', house: '713.2,-2034.1', side: 'w', x: 4.6, y: 2.92, z: 1.2, w: 4.5, h: 1.3, look: 'orangebig', bn: 'নাট-বল্টু স্যানিটারি', en: 'NUT-BOLTU SANITARY & HARDWARE', more: 'পাইপ • টেপ • বালতি • ঢিলা স্ক্রু টাইট করি' },
  { id: 'spice-mill', pic: 'east-1987-w, east-1975', house: '701.1,-1976.3', side: 'e', x: 9.1, y: 2.5, z: 1.0, w: 4.1, h: 0.5, look: 'yellowbig', bn: 'ঝাঁঝ মসলা মিল', en: 'JHAJH SPICE MILL • হলুদ • মরিচ • হাঁচি ফ্রি' },
  { id: 'worn-board', pic: 'east-1975', house: '701.1,-1976.3', side: 'e', x: 0.1, y: 2.58, z: 0.5, w: 4.6, h: 0.46, look: 'cream', bn: 'কাঠবিড়ালি ফার্নিচার', en: 'KATHBIRALI FURNITURE' },
  { id: 'wall-banner', pic: 'eroad-a', house: '724.7,-1940.2', side: 'w', x: 0.3, y: 0.85, z: 0.12, w: 3.7, h: 1.25, look: 'white', bn: 'ঘুড়ি উৎসব, ছাদে ছাদে', en: 'KITE FESTIVAL • সুতা নিজের, আকাশ সবার' },
  // Road 7 and the middle road
  { id: 'corner-shop-7', pic: 'r7-n-655', house: '647.8,-1966.4', side: 's', x: 0.1, y: 2.95, z: 0.9, w: 2.7, h: 0.58, look: 'wood', bn: 'এক ফোঁটা জেনারেল স্টোর', en: '' },
  { id: 'cosmetics', pic: 'mid-1970-e', house: '647.8,-1966.4', side: 'w', x: 5.8, y: 2.78, z: 1.0, w: 4.8, h: 0.6, look: 'red', bn: 'রূপের হাট কসমেটিক্স', en: 'RUPER HAT COSMETICS' },
  { id: 'tailor', pic: 'mid-a', house: '654.2,-1927.8', side: 'w', x: 0.15, y: 2.58, z: 0.55, w: 2.5, h: 0.46, look: 'red', bn: 'ফিতা মাস্টার টেইলার্স', en: 'FITA MASTER TAILORS' },
  // after the views straight at the fronts
  { id: 'care', pic: 'fronte-w 23.82527', house: '690.8,-2028.2', side: 'e', x: 9.1, y: 2.58, z: 0.3, w: 3.6, h: 0.46, look: 'cream', bn: 'সর্দি-কাশি কেয়ার', en: 'SHORDI-KASHI CARE CENTRE' },
  { id: 'brick-brother', pic: 'fronte-e 23.82527', house: '713.2,-2034.1', side: 'w', x: 0.0, y: 2.58, z: 0.5, w: 2.1, h: 0.46, look: 'green', bn: 'ইটের ভাই ট্রেডিং', en: 'ITER BHAI TRADING' },
  { id: 'library', pic: 'fronte-e 23.82447', house: '724.7,-1940.2', side: 'w', x: 9.4, y: 1.0, z: 0.12, w: 3.4, h: 0.95, look: 'green', bn: 'পাড়ার লাইব্রেরি', en: 'PARAR LIBRARY • বই ফেরত দিন, চা খান' },
  { id: 'bedding', pic: 'fronte-w 23.82447', house: '705,-1952.7', side: 'e', x: 1.9, y: 2.72, z: 0.95, w: 3.2, h: 0.5, look: 'red', bn: 'তুলতুল বেডিং', en: 'TULTUL BEDDING' },
  { id: 'blue-shutters', pic: 'front8-s 23.82490', house: '629.2,-1978.5', side: 'e', x: 7.1, y: 2.6, z: 0.24, w: 6.1, h: 0.42, look: 'red', bn: 'নীল শাটার জেনারেল স্টোর', en: '' },
  { id: 'gate-shop', pic: 'frontm-w 23.82520', house: '624.2,-2018.2', side: 'e', x: 7.3, y: 2.76, z: 0.85, w: 1.7, h: 0.4, look: 'wood', bn: 'গেটের দোকান', en: '' },
  { id: 'kids-school', pic: 'front33-s 23.82537', house: '713.2,-2034.1', side: 'n', x: 0.4, y: 2.45, z: 0.07, w: 5.6, h: 0.55, look: 'white', bn: 'ফুলঝুরি শিশু স্কুল', en: 'FULJHURI KIDS SCHOOL' },
  { id: 'science-college', pic: 'road 7 h170 x 612', house: '613.6,-1936', side: 'n', x: 4.95, y: 0.98, z: 0.09, w: 2.9, h: 1.45, look: 'schoolwall', bn: 'জটিল সায়েন্স কলেজ', en: 'JOTIL SCIENCE COLLEGE', more: 'সহজ ভর্তি, কঠিন অঙ্ক' },
  { id: 'coaching-green', pic: 'road 6 h170 x 684', house: '690.8,-1914.2', side: 'n', x: 1.3, y: 0.95, z: 0.09, w: 2.4, h: 1.0, look: 'limewall', bn: 'সবুজ পাতা কোচিং', en: 'SHOBUJ PATA COACHING', more: 'ভর্তি চলছে, ঘুম বন্ধ' },
  { id: 'kids-branch', pic: 'road 6 h170 x 746', house: '759.2,-1924.4', side: 'n', x: 0.35, y: 0.75, z: 0.09, w: 2.8, h: 1.3, look: 'creamwall', bn: 'অক্ষর কিন্ডারগার্টেন', en: 'OKKHOR KINDERGARTEN', more: 'শাখা দুই, দুষ্টুমি এক নম্বর' },
  { id: 'corner-snacks', pic: 'road 6 h170 x 729', house: '729.7,-1921.3', side: 'n', x: 2.6, y: 2.62, z: 0.72, w: 1.7, h: 0.4, look: 'cream', bn: 'চিপস কর্নার', en: '' },
  { id: 'fridge-shop', pic: 'fronte6-w 23.82406', house: '714.4,-1897.3', side: 'e', x: 2.7, y: 2.46, z: 0.26, w: 5.2, h: 0.42, look: 'wood', bn: 'ঠান্ডা মাথা ফ্রিজ মেরামত', en: '' },
  { id: 'cycle-shop', pic: 'fronte6-e 23.82393', house: '733.2,-1879.9', side: 'w', x: 1.6, y: 2.98, z: 0.3, w: 2.4, h: 0.44, look: 'blueold', bn: 'প্যাডেল সাইকেল ঘর', en: '' },
  { id: 'tailor-green', pic: 'mid-b h350', house: '642,-1884.6', side: 'e', x: 0.9, y: 2.46, z: 0.26, w: 4.4, h: 0.42, look: 'red', bn: 'মাপ ঠিক টেইলার্স', en: '' },
  { id: 'library-green', pic: 'mid-b h170', house: '642,-1884.6', side: 'e', x: 7.4, y: 2.46, z: 0.26, w: 5.2, h: 0.42, look: 'cream', bn: 'পাতা উল্টাও লাইব্রেরি', en: '' },
  { id: 'pharmacy-yellow', pic: 'west-c h260', house: '551.3,-1924.2', side: 'e', x: 0.8, y: 2.5, z: 0.26, w: 4.4, h: 0.44, look: 'yellowbig', bn: 'সুস্থ থাকুন ফার্মেসি', en: '' },
  { id: 'wall-flower', pic: 'west-a h170', house: '556.9,-1991.3', side: 'w', x: 0.9, y: 0.35, z: 0.1, w: 2.6, h: 1.75, look: 'mural', flat: 1, bn: '', en: '' },
  { id: 'school-white', pic: 'mid-c h80', house: '662.2,-1859.5', side: 'w', x: 2.2, y: 0.55, z: 0.09, w: 2.9, h: 1.7, look: 'schoolwall', bn: 'ঝিলিমিলি স্কুল', en: 'JHILIMILI SCHOOL', more: 'প্লে থেকে পঞ্চম, টিফিন নিজের' },
  { id: 'school-lime', pic: 'mid-c h80', house: '662.2,-1859.5', side: 'w', x: 11.9, y: 0.6, z: 0.09, w: 2.6, h: 1.4, look: 'limewall', bn: 'টিয়া পাখি পাঠশালা', en: 'TIA PAKHI SCHOOL', more: 'মুখস্থ নয়, বুঝে পড়ি' },
  { id: 'decorator-old', pic: 'mid-c h170', house: '650.7,-1864', side: 'e', x: 0.3, y: 2.62, z: 0.14, w: 6.4, h: 0.5, look: 'cream', bn: 'আলো ঝলমল ডেকোরেটর', en: '' },
  { id: 'wall-ball', pic: 'mid-d h170', house: '672.6,-1813.8', side: 'w', x: 0.5, y: 0.35, z: 0.1, w: 4.2, h: 1.9, look: 'ballwall', flat: 1, bn: 'খেলা হবে বিকেলে', en: '' },
  { id: 'cleaners', pic: 'eroad-d h170', house: '748.7,-1828.1', side: 'w', x: 0.2, y: 2.74, z: 0.3, w: 5.0, h: 0.42, look: 'blueold', bn: 'ঝকঝকে ড্রাই ক্লিনার্স', en: '' },
  { id: 'medicine-purple', pic: 'eroad-d h170', house: '724.2,-1822.4', side: 'e', x: 10.7, y: 2.5, z: 0.75, w: 3.0, h: 0.46, look: 'purple', bn: 'দুই চামচ মেডিসিন', en: '' },
  { id: 'academy-white', pic: 'eroad-d h350', house: '722.1,-1838.8', side: 'e', x: 1.3, y: 2.18, z: 0.16, w: 5.4, h: 0.72, look: 'white', bn: 'বর্ণমালা একাডেমি', en: 'BORNOMALA ACADEMY' },
];
