// Presses slices of memory for home.js, and unfolds them again, away from the page. In: { i, u } bytes -> { i, b } a Blob; { i, b } a Blob -> { i, u } the bytes. Nothing is kept here.
const run = (s, T) => new Response(s.pipeThrough(new T('gzip')));
onmessage = async ({ data: { i, u, b } }) => { try { if (u) postMessage({ i, b: await run(new Blob([u]).stream(), CompressionStream).blob() }); else { const a = new Uint8Array(await run(b.stream(), DecompressionStream).arrayBuffer()); postMessage({ i, u: a }, [a.buffer]); } } catch (e) { postMessage({ i, err: String(e) }); } };
