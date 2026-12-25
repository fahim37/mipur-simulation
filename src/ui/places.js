// Places one can look for: what the marks on the maps mean, in the order of the list on the big map. A tap on a line there marks the nearest one.
export const PLACES = [['job', 'কাজ', 'Jobs'], ['arms', 'অস্ত্রের দোকান', 'Weapon store'], ['bhai', 'ছোট ভাই: ফ্রি গুলি', 'Choto bhai: free rounds'], ['garage', 'ওয়ার্কশপ: বেচা, রং', 'Workshop: sell, paint'], ['bank', 'ব্যাংক', 'Bank'], ['rob', 'লুটের দোকান', 'Shops to rob'], ['tea', 'চা: শক্তি ফেরে', 'Tea: health'], ['shop', 'কাপড়', 'Clothes'], ['metro', 'মেট্রো স্টেশন', 'Metro station']];
const N = Object.fromEntries(PLACES.map(([k, bn, en]) => [k, { bn, en }])); N.bhai = { bn: 'ছোট ভাই', en: 'Choto bhai' }; N.garage = { bn: 'ওয়ার্কশপ', en: 'Workshop' }; N.tea = { bn: 'চায়ের দোকান', en: 'Tea stall' }; N.shop = { bn: 'কাপড়ের দোকান', en: 'Clothes shop' }; N.rob = { bn: 'দোকান', en: 'Shop' }; N.job = { bn: 'কাজ', en: 'Job' }; N.bus = { bn: 'বাসস্ট্যান্ড: ড্রাইভারি', en: 'Bus stand: drive a bus' }; N.vehicle = { bn: 'গাড়ি', en: 'Vehicle' };
/** What to call a mark: its own label, or the name of its kind. */
export const nameOf = (b) => b.label || N[b.kind] || null;
/** The nearest place of a kind. */
export function nearest(list, kind, x, z) { let b = null, m = 1e9; for (const q of list || []) if (q.kind === kind) { const d = Math.hypot(q.x - x, q.z - z); if (d < m) { m = d; b = q; } } return b && { ...b, d: m }; }
