// Signs are painted on the page, not in the workers: stand-ins for the canvas and the fonts. Import this before everything else.
const none = new Proxy(function () { }, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : none), set: () => true, apply: () => none, construct: () => none }), canvas = () => ({ width: 1, height: 1, getContext: () => none });
self.document ??= { createElement: canvas, fonts: { add() { } } }; self.FontFace = class { load() { return Promise.resolve(this); } };
