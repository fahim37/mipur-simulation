// three.js sends arrays of uniforms (shadow matrices, wheels, paint) again for every material, also when the shader still has the very same numbers from the one before:
// 60 to 70 of some 500 calls a frame on a phone. Each place in a shader remembers here what it was sent last.
export function skipSame(gl) {
  const wrap = (k, m) => { const f = gl[k]; gl[k] = function (at, a, b) { const v = m ? b : a, n = v.length; if (at && (!m || n > 16)) { /* single matrices three.js compares itself */ const c = at.sent; if (c && c.length === n) { let i = 0; while (i < n && c[i] === v[i]) i++; if (i === n) return; for (; i < n; i++) c[i] = v[i]; } else at.sent = Float32Array.from(v); } if (m) f.call(gl, at, a, v); else f.call(gl, at, v); }; };
  wrap('uniform1fv'); wrap('uniform3fv'); wrap('uniform4fv'); wrap('uniformMatrix4fv', true);
}
