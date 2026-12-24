// One filmic grade, used by the desktop composite pass and inlined into phone materials.
export const GLSL_GRADE = /* glsl */`
vec3 tmU( vec3 x ) {
  const float P = 1.0, a = 1.05, m = 0.22, l = 0.36, c = 1.36;
  float l0 = ( P - m ) * l / a, S0 = m + l0, S1 = m + a * l0, C2 = a * P / ( P - S1 ), CP = - C2 / P;
  vec3 w0 = 1.0 - smoothstep( vec3( 0.0 ), vec3( m ), x ), w2 = step( vec3( m + l0 ), x ), w1 = 1.0 - w0 - w2;
  return ( m * pow( max( x, 1e-5 ) / m, vec3( c ) ) ) * w0 + ( m + a * ( x - m ) ) * w1 + ( P - ( P - S1 ) * exp( CP * ( x - S0 ) ) ) * w2;
}
vec3 grade( vec3 c ) {
  c = max( c, 0.0 ) * 0.90;
  float L = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) );
  c = max( mix( vec3( L ), c, 1.16 ), 0.0 );
  float pk = max( c.r, max( c.g, c.b ) );
  vec3 t = tmU( c ); vec3 h = c / max( pk, 1e-5 ) * tmU( vec3( pk ) ); t = mix( t, h, 0.28 );       // keep hue in the highlights
  t = pow( clamp( t, 0.0, 1.0 ), vec3( 0.985, 1.0, 1.02 ) );
  return mix( t * 12.92, 1.055 * pow( max( t, 1e-5 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, t ) );
}`;
