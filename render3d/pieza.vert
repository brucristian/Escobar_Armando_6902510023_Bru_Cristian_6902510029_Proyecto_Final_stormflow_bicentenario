#version 330

in vec3 pos, normal;
in float material;
uniform float entrada, salida;
uniform float giro, alto, aspecto, zoom, nivel, tiempo;
out vec3 N, P, V;
out float M;

// Transforma cada vértice para la cámara y desplaza el agua según el flujo y el tiempo.
void main() {
    vec3 p = pos;
    vec3 n = normal;
    if (material > 9.5) {
        bool entra = material < 10.5;
        float q = entra ? entrada : salida;
        float r = q > 0. ? .065 + .225 * sqrt(q) : 0.;
        float u = p.x;
        float caida = max(0., 1. - u * 1.91);
        float x = entra ? mix(-.20, -2.35, u) : mix(.34, 2.60, u);
        float y = entra ? .48 - 1.72 * caida * caida : -1.265 + r;
        p = vec3(x, y + p.y * r, p.z * r);
        if (q <= 0.)
            p = vec3(0.);
    } else if (material > 7.5) {
        float onda = .026 * sin(8. * p.x - tiempo * 5. + p.z * 2.) +
                     .019 * cos(11. * p.z + tiempo * 3.);
        p.y = mix(-1.29, nivel + onda, p.y);
        if (material > 8.5)
            n = normalize(vec3(-.21 * cos(8. * p.x - tiempo * 5. + p.z * 2.), 1.,
                               .2 * sin(11. * p.z + tiempo * 3.)));
    } else if (material > 4.5) {
        float ola = 0.047 * sin(5. * p.x - tiempo * 3. + p.z * 2.) +
                    0.025 * sin(11. * p.x - tiempo * 5. + p.z * 6.);
        float superficie = nivel + ola;
        if (material > 5.5) {
            p.y = superficie;
            if (material < 6.5)
                p.z *= sqrt(max(0., .85 - superficie * superficie));
            n = normalize(vec3(-.235 * cos(5. * p.x - tiempo * 3. + p.z * 2.) -
                                   .275 * cos(11. * p.x - tiempo * 5. + p.z * 6.),
                               1., -.11 * sin(6. * p.z + p.x * 5. - tiempo)));
        } else
            p.y = min(p.y, superficie);
    }
    float a = cos(giro), b = sin(giro), c = cos(alto), d = sin(alto);
    mat3 rot = mat3(a, -b * d, b * c, 0., c, d, -b, -a * d, a * c);
    vec3 q = rot * p;
    V = vec3(0., 0., 8.) - q;
    float w = 8. - q.z;
    gl_Position =
        vec4(q.xy * zoom * min(aspecto / 6.5, 1. / 4.25) * 14.5 / vec2(aspecto, 1.),
             -q.z, w);
    N = rot * n;
    P = p;
    M = material;
}