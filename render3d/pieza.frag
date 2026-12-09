#version 330
out vec4 color;

in vec3 N, P, V;
in float M;
uniform float tiempo;

// Calcula la luz, el color y la transparencia del píxel según su material.
void main() {
    vec3 n = normalize(N), v = normalize(V);
    if (dot(n, v) < 0.)
        n = -n;
    vec3 r = reflect(-v, n);
    float top = max(0., dot(n, normalize(vec3(-.4, .8, .45))));
    float rim = pow(1. - abs(dot(n, v)), 3.);
    float soft = pow(max(0., dot(r, normalize(vec3(-.1, .8, .5)))), 12.);
    float strip =
        exp(-pow(abs(r.y - .62) * 10., 2.)) + .6 * exp(-pow(abs(r.y + .5) * 18., 2.));
    vec3 base = vec3(.663, .737, .804);
    if (M > 0.5)
        base = vec3(.47, .57, .65);
    if (M > 1.5)
        base = vec3(.075, .12, .16);
    if (M > 2.5)
        base = vec3(.906, .933, .976);
    if (M > 3.5)
        base = vec3(.28, .36, .41);
    vec3 col = base * (.52 + .6 * top + .13 * n.y) +
               vec3(.24, .29, .34) * (soft + .6 * strip + .46 * rim);
    if (M > 4.5) {
        float l = sin(12. * P.x + 4. * P.z - tiempo * 6. + sin(9. * P.z + tiempo));
        col = mix(vec3(.015, .26, .49), vec3(.02, .77, .93),
                  clamp(.5 + .58 * P.y + .3 * n.y, 0., 1.));
        col += vec3(.08, .18, .20) * pow(.5 + .5 * l, 6.) +
               vec3(.5, .79, .87) * (soft + .44 * strip + .45 * rim);
    }
    if (M > 4.5)
        col = .52 * col + vec3(.11, .42, .58);
    color = vec4(col, M > 4.5 ? .72 : (M > .5 && M < 1.5 ? .20 : 1.));
}