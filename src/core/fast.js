// Imported first. Math.hypot of the browser is made for the extremes of the number range and takes 40 ns, a plain square root 2: traffic and people ask for a distance some thousand times a step.
const h = Math.hypot; Math.hypot = function (a, b, c) { return arguments.length === 2 ? Math.sqrt(a * a + b * b) : arguments.length === 3 ? Math.sqrt(a * a + b * b + c * c) : h.apply(Math, arguments); };
