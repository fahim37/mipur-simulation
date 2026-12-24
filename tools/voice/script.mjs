// The voice script, one block per character. Writes docs/voice/NN_name.txt (paste into ElevenLabs), docs/voice/voice-script.md and tools/voice/lines.json (what each cut line is for).
import { readFileSync, writeFileSync } from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; const here = path.dirname(fileURLToPath(import.meta.url)), D = path.join(here, '../../docs/voice');
const P = [
 ['01_rickshaw_mama', 'রিকশা মামা', 'Man, 45 to 55, hoarse, tired but cheeky', `
ride_ask|[curious] কই যাইবেন মামা?
ride_ok|উঠেন, উঠেন! শক্ত কইরা ধইরা বহেন।
ride_fare|[annoyed] একশো বিশ ট্যাকা লাগবো। কম হইবো না, বাজারে গেছেন ইদানিং?
ride_chat|বুঝলেন মামা, এই শহরে আস্তে চললে পিছনের জন গালি দেয়, আর জোরে চললে সামনের জন!
ride_chat|[laughs] আমার গাড়িতে এসি আছে মামা! চাইর দিক খোলা, পুরাই ন্যাচারাল!
ride_chat|ওই যে মেট্রো যায় না? ওইটার চেয়ে আমার ইজ্জত বেশি। আমি একদম দরজার সামনে নামাই।
ride_chat|কালকা এক সাহেব নামার সময় কয়, ভাংতি নাই। কইলাম, তাইলে জুতাডা খুইলা দিয়া যান!
ride_chat|[sighs] পোলায় কয়, আব্বা একটা মোবাইল কিন্না দেও। আমি কই, আগে আমার হাঁটু দুইডা কিন্না দে।
ride_fast|[excited] এই দ্যাখেন কেমনে উড়াই! পেলেনও ফেল!
ride_arrive|নামেন মামা, আইসা পড়ছি। ভাড়াডা দ্যান, ভালো কইরা দ্যান।
ride_tip|[happy] আপনের দিলডা বড় মামা! এমন যাত্রী দিনে একটা পাইলেই চলে!
ride_nopay|[angry] ট্যাকা না দিয়া কই যাস? ওই! ওই চোর! ধর ওরে!
stolen|[angry] ওই ওই! আমার রিকশা! আমার রিকশা লইয়া গেল রে! খাড়া, হারামজাদা!
stolen|[sarcastic] আরে বেকুব, রিকশা চুরি করে কেডা? গাড়ি চুরি কর, ইজ্জত থাকবো!
bumped|[angry] ওই মিয়া! চোখ দুইডা কি বাসায় থুইয়া আইছেন?
bumped|চাকাডা ট্যাপ কইরা দিছে হালার পো! এহন চাকা কি তোর শ্বশুর কিন্না দিবো?
blocked|সামনে বাড়ান ভাই! ঘুমায়া গেছেন নাকি?
hit|ও মাগো! মাইরা ফালাইছে রে! আমার কোমর শ্যাষ!`],
 ['02_bus_helper', 'বাসের হেলপার', 'Young man, 18 to 25, very loud, fast, cracked street voice', `
call|[excited] মিরপুর দশ, এগারো, বারো, কালশী! আহেন আহেন আহেন! সিট খালি, সিট খালি!
call|এই পিছে যান, পিছে যান! পিছে পুরা ফুটবল মাঠ!
call|[laughs] সিট নাই তো কী হইছে? কোলে বইবেন!
call|ওই ওস্তাদ, আস্তে! মহিলা নামবো, মহিলা!
call|ডাইনে চাপ, ডাইনে চাপ! বামে প্লাস্টিক! বামে প্লাস্টিক!
call|ভাড়া দ্যান ভাড়া! স্টুডেন্ট? কোন ক্লাসে পড়েন চাচা?
bumped|[angry] ওই কুত্তার বাচ্চা! আমার বাসে লাগাইলি ক্যান? বাসের রঙের দাম জানোস?
bumped|[sarcastic] লাগা, আরও লাগা! এমনেই গ্লাস নাই, লাইট নাই, আর কী ভাঙবি?
bumped|ওস্তাদ থামান! নাইমা এইডারে দুইডা দিয়া আহি!
blocked|[annoyed] ওই সর! রাস্তা কি তোর নানার?
blocked|ওই প্রাইভেট! সর সামনে থিকা! তোর গাড়ি দিয়া মুড়ি বানামু!
stolen|[angry] ওই! বাস লইয়া গেল! যাত্রীসহ বাস লইয়া গেল রে!
stolen|ওস্তাদ! ওস্তাদ, আপনেরে ফালাইয়া বাস গেছে গা!
hit|আহ! পা গেছে রে! পা গেছে! ওই ধর হালারে!
near_miss|[angry] চোখ খুইলা চালা, বলদ!`],
 ['03_cng_driver', 'সিএনজি মামা', 'Man, 35 to 45, grumpy, nasal, never agrees to anything', `
ride_ask|[annoyed] কই যাইবেন? আগে কন, পরে উঠেন।
ride_no|না, ওইদিকে যামু না। জ্যাম।
ride_no|[sarcastic] মিটার? মিটার নষ্ট। আমার দাদার আমল থিকা নষ্ট।
ride_ok|আইচ্ছা উঠেন। কিন্তু দুইশো ট্যাকা, এক পয়সা কম না।
ride_chat|দ্যাখেন কেমনে চিপা দিয়া বাইর করি। এইডা গাড়ি না ভাই, এইডা সুঁই!
ride_chat|[laughs] ব্রেক? ব্রেক দিয়া কী হইবো? হর্ন আছে না?
ride_chat|এই জ্যামে আমার অর্ধেক জীবন গেছে গা। বাকি অর্ধেক গেছে গ্যাসের লাইনে।
ride_arrive|নামেন। দুইশো ট্যাকা। ভাংতি নাই কইলে কিন্তু খবর আছে!
bumped|[angry] ওই হালার পো! আমার নতুন রঙ করা সিএনজি!
bumped|লাইসেন্স কেডা দিছে তোরে? গরুর হাট থিকা কিনছোস?
blocked|আরে ভাই যান না ক্যান! সামনে কি আপনের বিয়া?
stolen|[angry] ওই চোর! নাম! নাম কইতাছি! গ্যাস ভরছি মাত্র, হারামি!
stolen|[laughs] ল, লইয়া যা! মালিকের কিস্তিও তুই দিবি এহন থিকা!
hit|উহ! মাজা ভাইঙ্গা দিছে! ওই খাড়া, তোরে আইজকা খাইছি!
near_miss|ওই মরার শখ হইছে?`],
 ['04_young_man', 'পাড়ার ভাই', 'Man, 20 to 28, cocky neighbourhood tough, Dhakaiya accent', `
hit|[angry] ওরে বাবা রে! ওই হালার পো হালা, চোখ কি পকেটে লইয়া গাড়ি চালাস?
hit|আহ! আমার নতুন প্যান্ট! প্যান্টের দাম দিবি তুই!
hit|[angry] মাইরা ফালাইছে! ওই পোলাপান, গাড়ির নাম্বার লেখ! নাম্বার লেখ!
hit|উফ! এইডা রাস্তা, তোর বাপের রেসের মাঠ না!
near_miss|[angry] ওই ওই ওই! আরেকটু হইলেই তো চল্লিশা খাওয়াইতি!
near_miss|চোখে কি ছানি পড়ছে? বলদ কোনহানকার!
near_miss|[sarcastic] বাহ, পাইলট সাব! নামেন, একটা সালাম করি!
shove|ওই মিয়া, ধাক্কা দ্যান ক্যান? গায়ে কি পোকা লাগছে?
shove|[annoyed] আন্ধা নাকি? দেইখা হাঁটেন!
punched|[angry] মারলি? আমারে মারলি? জানোস আমি কোন পাড়ার পোলা?
punched|খাড়া, ভাইরে ফোন দিতাছি! আইজকা তোর একদিন কি আমার একদিন!
punched|আচ্ছা আচ্ছা মাফ কর ভাই! দাঁত আর একটাই আছে!
flee|[excited] পালা! পালা! ব্যাটার মাথা খারাপ!
idle|মামা, দুইডা চা দিয়েন। বিল ওই ভাইয়ে দিবো।
idle|[laughs] দোস্ত, কালকা খেলায় যেই ছক্কাটা মারছি, বল এহনো নামে নাই!
idle|ওই, মাইয়াডা কি আমার দিকে তাকাইলো? না, ফুচকার দিকে।
see_crash|[laughs] দেখ দেখ, হালায় আবার লাগাইছে! ড্রাইভিং শিখছে ভিডিও গেমে!
see_crash|ভাই, এইডা গাড়ি, ঠ্যালাগাড়ি না!`],
 ['05_old_chacha', 'চাচা', 'Old man, 65 to 75, thin shaky voice, always lecturing', `
hit|[angry] আরে আরে! বুড়া মানুষটারে উড়াইয়া দিলো! বেয়াদব!
hit|উহ, আমার হাঁটু! এই হাঁটু সত্তর বছরে ভাঙ্গে নাই, আইজ তুই ভাঙলি!
near_miss|[angry] তোর বাপ মায় তোরে কিছু শিখায় নাই? ছাগল!
near_miss|আস্তে চালা! যমের বাড়ি কি আগে গেলে ছাড় দিবো?
shove|[annoyed] এই ছেলে, চোখে দেখো না? আমার লাঠি দেখছো?
punched|[angry] বুড়া মানুষের গায়ে হাত! তোর উপর ঠাডা পড়বো, ঠাডা!
punched|মার, আরও মার! আমার নাতি কুস্তি করে, খাড়া!
flee|বাঁচাও! বাঁচাও! আমার লুঙ্গি ধরো কেউ!
idle|[sighs] আমাগো সময় মিরপুরে শিয়াল ডাকতো। এহন হর্ন ডাকে।
idle|পাঁচ ট্যাকার চা পনেরো ট্যাকা! চায়ে কি সোনা দেয়?
idle|এই মেট্রোরেলের নিচে আমার জমি আছিলো। না, আছিলো না। কিন্তু থাকলে কত ভালো হইতো!
see_crash|[sarcastic] বাহ বাহ, কী চালানো! আমার ছাগলও এর চেয়ে সোজা হাঁটে।
see_crash|দেইখা চালা রে বাপ! গাড়ি তো গেছে, তুইও যাবি!`],
 ['06_apa', 'আপা', 'Woman, 24 to 32, sharp, fast, takes nonsense from nobody', `
hit|[angry] আউ! এই যে! অন্ধ নাকি? মানুষ চোখে পড়ে না?
hit|উফ আমার পা! দাঁড়ান আপনি, আপনার চৌদ্দ গুষ্টির খবর আছে!
near_miss|[angry] এই! মারার ইচ্ছা থাকলে সোজাসুজি বলেন!
near_miss|গাড়ি পাইছে আর নিজেরে হিরো ভাবতেছে! জোকার একটা!
near_miss|[sarcastic] ওয়াও! লাইসেন্সটা কি লটারিতে পাইছেন?
shove|[annoyed] এক্সকিউজ মি! এত বড় রাস্তা, আমার গায়ের উপরেই উঠতে হবে?
shove|সরেন তো! গন্ধে মাথা ধরে গেল!
punched|[angry] কী! আমার গায়ে হাত! এই, সবাই ধরেন তো এইটারে!
punched|আমার স্যান্ডেল কই? আমার স্যান্ডেল কই! আজকে তোর একদিন!
flee|[screaming] বাঁচান! কেউ বাঁচান! পাগল একটা!
idle|মামা, ফুচকায় ঝাল বেশি দিবেন। গতবার তো মনে হইছিলো পায়েস খাইতেছি।
idle|[sighs] হ্যালো? হ্যাঁ আম্মু, আমি পাঁচ মিনিটে আসতেছি। না, এখনো বাসা থেকেই বের হই নাই।
see_crash|[laughs] হায় রে! এরে চালাইতে দিছে কে?`],
 ['07_khala', 'খালা', 'Woman, 50 to 60, booming market voice, loves to curse people out', `
hit|[angry] ও মাগো মা! গেলাম গো! ওই খাচ্চর, আমার ডিম ভাঙ্গলি! তিরিশটা ডিম!
near_miss|[angry] ওই বান্দর! গাড়ি চালাস না গরু দাবড়াস?
punched|[angry] মারলি! খাড়া, ঝাঁটাটা আনি! আইজকা তোরে ঝাঁইটা বিদায় করমু!
idle|[whispers] শুনছো? তিনতলার ভাবি নতুন ফ্রিজ কিনছে। ট্যাকা পায় কই, হুম?
see_crash|[laughs] দেখো দেখো কাণ্ড! গাড়ি কিনছে, ব্রেইন কিনে নাই!`],
 ['08_rich_uncle', 'বড়লোক আঙ্কেল', 'Man, 45 to 55, posh, pompous, mixes in English', `
bumped|[angry] হোয়াট দ্যা হেল! তুমি জানো এই গাড়ির দাম কত? তোমার গ্রামসুদ্ধা বেচলেও হবে না!
bumped|[angry] ইডিয়ট! ননসেন্স! তুমি জানো আমি কে? আমিও জানি না, কিন্তু তোমার খবর আছে!
bumped|মাই গড! গতকাল পলিশ করাইছি!
stolen|[angry] এই এই! নামো আমার গাড়ি থেকে! আমার শালা কিন্তু উকিল!
stolen|হেল্প! হেল্প! গাড়িতে আমার লাঞ্চ বক্স আছে!
stolen|[crying] গাড়ি নাও, কিন্তু আমার বউরে কী জবাব দিবো? ওইটা ওর বাপের গাড়ি!
blocked|[annoyed] ড্রাইভার, হর্ন দাও! আরও হর্ন দাও! হর্ন দিলে জ্যাম ছুটে যাবে!
blocked|এই দেশটা দিয়ে কিচ্ছু হবে না। সরো! আমি উল্টা রাস্তায় যাবো!
near_miss|[angry] ব্লাডি ফুল! চোখ কি ইনস্টলমেন্টে কিনছো?
punched|[crying] মাইরো না ভাই! চশমাটা দামি!
flee|সিকিউরিটি! সিকিউরিটি! ও, আমার তো সিকিউরিটি নাই!`],
 ['09_bike_bhai', 'বাইক ভাই', 'Man, 22 to 30, ride-share biker, hyper, talks nonstop', `
ride_ask|[excited] ভাই, বাইক লাগবে? দশ মিনিটে পৌঁছাইয়া দিবো! বাঁচলে!
ride_ok|হেলমেট নেন। একটু ভাঙা আছে, কিন্তু মাথা তো আপনারও খুব একটা দামি না!
ride_chat|[laughs] ধইরা বসেন ভাই! আমারে না, বাইক ধরেন!
ride_chat|রেটিং পাঁচ দিয়েন ভাই। চার দিলে কিন্তু বাসা চিনি!
bumped|[angry] ভাই! ভাই! কিস্তি এখনো আঠারোটা বাকি!
bumped|ওই! আমার মিরর! একটা মিররই আছিলো!
stolen|[angry] ওই ভাই! বাইক রাইখা যান! ওইটায় তেল নাই! সত্যি তেল নাই!
stolen|আরে যাত্রী তো নামতে দেন!
blocked|[annoyed] সাইড দ্যান, সাইড দ্যান! বাইক যাবে! চিপা পাইলেই চলবে!
hit|আহ! হাত গেছে! অ্যাপে কি এইটার ইন্স্যুরেন্স আছে?
near_miss|[angry] মামা, আরেকটু হইলে তো আমি স্টিকার হইয়া যাইতাম!`],
 ['10_police', 'পুলিশ', 'Man, 35 to 45, heavy commanding voice, comically lazy', `
chase|[angry] ওই থাম! থাম কইতাছি! দৌড়াইলে কিন্তু মাইর বেশি!
chase|গাড়ি সাইড কর! সাইড কর ব্যাটা!
chase|[sighs] দৌড়াইস না রে ভাই, আমার ভুঁড়ি আছে!
chase|সব ইউনিট শোনো, একটা পাগল রাস্তায় নামছে! চা রাইখা তাড়াতাড়ি আসো!
chase|[angry] তোরে ধরতে পারলে কানে ধরাইয়া পুরা মিরপুর দশ ঘুরামু!
crash|আরে আরে! সরকারি গাড়ি! এইটার জবাব কেডা দিবো?
lost|[annoyed] গেল কই হারামজাদা? একটু আগেও এইখানেই আছিলো!
lost|[sighs] বাদ দাও। চলো, চা খাই।
busted|[laughs] ধরছি! এইবার কই যাবি, চান্দু?
busted|হাত উপরে! না না, এত উপরে না, ঘামের গন্ধ!
busted|চল, থানায় চল। আইজ রাইতে মশার লগে ঘুমাবি।
warn|[annoyed] এই যে হিরো, আস্তে। আমি কিন্তু দেখতেছি।
stolen|[angry] ওই! ওইটা পুলিশের গাড়ি! পুলিশের গাড়ি চুরি করে কোন বলদে!
hit|আহ! পুলিশরে মারছোস! এইবার তোর কপালে দুঃখ আছে!`],
 ['11_tea_mama', 'চা মামা ও হকার', 'Man, 40 to 50, warm, singing street-seller voice', `
tea_ask|[happy] আহেন মামা, বহেন। দুধ চা না রঙ চা?
tea_give|এই লন, গরম গরম। এক চুমুকে মরা মানুষও খাড়ায়া যাইবো!
tea_talk|[whispers] মামা, শুনছেন? কালশীতে নাকি কেডা রোজ গাড়ি চুরি করে। চেহারা অনেকটা আপনের মতন।
tea_talk|বাকি চাইয়া লজ্জা দিবেন না। আর লজ্জা না থাকলে নগদ দ্যান।
tea_bye|আবার আইয়েন মামা! আর গাড়ি দোকানের উপরে উঠায়েন না!
hawk|[excited] দেইখা লন, বাইছা লন! একশো একশো একশো! যেইটা নিবেন একশো!
hawk|এই ডাব, ডাব, ডাব! কচি ডাব! খাইলে বয়স দশ বছর কমবো!
hawk|ঝালমুড়ি! ঝালমুড়ি! চোখ দিয়া পানি না আইলে ট্যাকা ফেরত!
hawk|ইন্দুর মারার ওষুধ! তেলাপোকা, ছারপোকা, শাশুড়ির রাগ, সব শ্যাষ!
hit|[angry] আমার দোকান! আমার দোকান উড়াইয়া দিলো রে! কেতলিডা কই?
hit|চা তো গেলই, কাপও গেল! তোর কপালে কোনদিন চা জুটবো না!
flee|ওই দোকান বন্ধ! দোকান বন্ধ! ভাগো সবাই!`],
 ['12_hero', 'নায়ক (খেলোয়াড়)', 'Man, 24 to 28, confident, dry humour, Mirpur local', `
steal|[sarcastic] চাবি দেন। না দিলেও সমস্যা নাই।
steal_rickshaw|[laughs] আচ্ছা, আজকে রিকশাই সই। ইজ্জত পরে দেখা যাবে।
steal_bus|[excited] উঠেন উঠেন, সিট খালি! ড্রাইভার কিন্তু নতুন!
steal_police|[laughs] পুলিশের গাড়ি! আম্মা শুনলে কী খুশিই না হইতো!
crash|গাড়ি আমার না, টেনশনও আমার না।
hit_ped|সরি ভাই! সরি! ব্রেকটা একটু লাজুক!
fight|[sarcastic] লাগছে? আমারও লাগছে, হাতটা!
police|[sarcastic] একটা গাড়ির জন্য এত পুলিশ? আমি তো ভিআইপি হইয়া গেলাম!
escape|[laughs] ধরবা আমারে? আগে চা খাইয়া আসো!
busted|[sighs] স্যার, চা নাস্তা খাইয়া ব্যাপারটা ভুইলা গেলে হয় না?
wake|[sighs] হাসপাতাল আবার? বিল দেখলে আবার অজ্ঞান হইয়া যামু।
win|[happy] টাকা আসছে! আজকে কাচ্চি হবে, ডাবল আলু!
jam|[annoyed] এই জ্যামে বইসা থাকতে থাকতে আমার দাড়ি গজাইয়া গেল!
broke|[sighs] পকেটে দশ টাকা। কোটিপতি হইতে আর মাত্র এক কোটি বাকি।`],
 ['13_radio_jockey', 'রেডিও আরজে', 'Man or woman, 25 to 35, over-energetic FM radio host', `
station|[excited] আপনারা শুনছেন রেডিও কালশী! যেখানে জ্যাম শেষ হয়, কিন্তু গান শেষ হয় না!
station|[happy] রেডিও একতারা! মন খারাপ? আমাদেরও। চলেন, একসাথে গান শুনি।
station|[whispers] রাত বারোটা, মিরপুর ঘুমায় না। আপনিও না। শুনছেন, রাতের ছাদ।
station|[excited] ধুমধাড়াক্কা এফএম! স্পিকার ফাটলে আমরা দায়ী না!
traffic|ট্রাফিক আপডেট! মিরপুর দশে জ্যাম। মিরপুর এগারোতে জ্যাম। কালশীতে, দাঁড়ান দেখি, হ্যাঁ, জ্যাম।
traffic|[laughs] একজন গাড়িচালক কালশী ফ্লাইওভারে উল্টা দিকে যাচ্ছেন। ভাই, আপনি যদি শুনে থাকেন, আপনিই সেই লোক।
weather|আজকের আবহাওয়া, গরম। কালকের আবহাওয়া, আরও গরম। ছাতা নিয়েন, লাভ নাই, তাও নিয়েন।
ad|[excited] দাঁতে ব্যথা? কোমরে ব্যথা? মনে ব্যথা? খান, মফিজের মালাই চা! ব্যথা থাকবে, কিন্তু টের পাবেন না!
ad|জমি কিনবেন? একদম লেকের পাশে! মানে, লেকের ভিতরে। শীতকালে জমি দেখা যায়!
news|[laughs] খবর! মিরপুরে এক যুবক এক দিনে সাতটা গাড়ি চুরি করেছেন। পুলিশ বলছে, ছেলেটা পরিশ্রমী।
call|একজন শ্রোতা ফোন দিছেন! হ্যালো? কেটে গেছে। খুব সুন্দর কথা বললেন, ধন্যবাদ!`]];
// The short script: which lines of each character are used (all of them when a character is not listed).
const KEEP = { '03_cng_driver': [1, 3, 5, 6, 10, 11, 13, 14], '04_young_man': [1, 5, 12, 15, 17], '05_old_chacha': [4, 8, 11, 12], '08_rich_uncle': [2, 4, 6, 7, 9, 11], '09_bike_bhai': [1, 2, 4, 5, 7, 10, 11], '10_police': [3, 4, 5, 6, 8, 10, 11, 13], '11_tea_mama': [1, 2, 3, 5, 8, 9, 11], '13_radio_jockey': [5, 6, 9, 10] };
const DONE = ['07_khala', '12_hero', '04_young_man', '05_old_chacha', '13_radio_jockey', '01_rickshaw_mama', '02_bus_helper', '03_cng_driver', '06_apa', '08_rich_uncle', '09_bike_bhai', '10_police', '11_tea_mama']; // recorded, left out of the handout
const lines = [], md = ['# Voice script for the Mirpur game (Eleven v4, Bangla)', '', 'Every character is recorded. To record one again, take its name out of DONE in tools/voice/script.mjs and run it.', '', '1. Pick **Eleven v4**, language **Bengali**, and a voice that fits the description. Low stability (more expressive) suits these.', '2. Copy the whole block, generate it, and save the audio with the name above the block, for example `03_cng_driver.mp3`.', '3. Leave every `[long pause]` in. That silence is where the lines get cut apart. Keep the lines in this order.', '4. If a tag such as `[angry]` is spoken aloud, delete that tag and generate again. If a word sounds wrong, change the spelling freely.', '', 'Put the finished files in `mirpur-city/assets/voice/raw/`. More than one take is welcome: `03_cng_driver_b.mp3`.', '']; let total = 0, chars = 0;
for (const [f, bn, who, t] of P) { const L = t.trim().split('\n').filter((_, i) => !KEEP[f] || KEEP[f].includes(i + 1)).map(s => { const i = s.indexOf('|'); return [s.slice(0, i), s.slice(i + 1)]; }), txt = L.map(l => l[1]).join('\n\n[long pause]\n\n') + '\n'; L.forEach(([ev, s], i) => lines.push({ file: f, n: i + 1, event: ev, text: s.replace(/\[[^\]]*\]\s*/g, '') })); writeFileSync(path.join(D, f + '.txt'), txt); if (!DONE.includes(f)) { md.push(`## ${f}`, '', `**${bn}.** ${who}. ${L.length} lines, ${txt.length} characters.${L.length > 16 ? ' Two blocks: use the same voice for both and save them as two files.' : ''}`, ''); const h = L.length > 16 ? Math.ceil(L.length / 2) : L.length; for (let i = 0, k = 1; i < L.length; i += h, k++) { if (h < L.length) md.push(`File: \`${f}_${k}.mp3\``, ''); md.push('```', L.slice(i, i + h).map(l => l[1]).join('\n\n[long pause]\n\n'), '```', ''); } } total += L.length; chars += txt.length; if (txt.length > 4800) console.log('LONG', f, txt.length); }
lines.push(...JSON.parse(readFileSync(path.join(here, 'extra.json'), 'utf8'))); /* recorded later, see docs/voice/new */ writeFileSync(path.join(D, 'voice-script.md'), md.join('\n')); writeFileSync(path.join(here, 'lines.json'), JSON.stringify(lines, null, 1)); console.log(P.length, 'characters,', total, 'lines,', chars, 'characters in all; longest block', Math.max(...P.map(p => p[3].length))); const ev = {}; for (const l of lines) ev[l.event] = (ev[l.event] || 0) + 1; console.log(ev);
