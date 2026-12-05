#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec2 panelSize;
} ubuf;

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
float noise2(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p) {
    return 0.55*noise2(p)+0.28*noise2(p*2.03+17.0)
         +0.12*noise2(p*4.11+31.0)+0.05*noise2(p*8.17+53.0);
}
vec3 temper(float t) {
    vec3 steel = vec3(0.25,0.28,0.31);
    vec3 straw = vec3(0.59,0.43,0.22);
    vec3 copper = vec3(0.45,0.23,0.15);
    vec3 purple = vec3(0.29,0.20,0.36);
    vec3 blue = vec3(0.15,0.29,0.47);
    vec3 soot = vec3(0.13,0.15,0.19);
    vec3 c = mix(steel,straw,smoothstep(0.02,0.22,t));
    c = mix(c,copper,smoothstep(0.22,0.37,t));
    c = mix(c,purple,smoothstep(0.37,0.53,t));
    c = mix(c,blue,smoothstep(0.53,0.72,t));
    return mix(c,soot,smoothstep(0.76,1.0,t));
}
void main() {
    vec2 uv = qt_TexCoord0;
    vec2 size = max(ubuf.panelSize, vec2(1.0));
    vec2 p = uv*size;
    float radius = min(14.0,min(size.x,size.y)*0.45);
    vec2 q = abs(p-size*0.5)-size*0.5+radius;
    float sdf = length(max(q,0.0))+min(max(q.x,q.y),0.0)-radius;
    float coverage = 1.0-smoothstep(-0.7,0.7,sdf);

    // Heat tint follows irregular bands through the metal, not a rainbow overlay.
    float distortion = fbm(vec2(p.x/24.0,p.y/92.0));
    float wave = 0.5+0.5*sin(uv.y*13.0+uv.x*2.7+distortion*4.5);
    float heat = clamp(0.12+0.75*wave+0.17*(distortion-0.5),0.0,1.0);
    vec3 col = temper(heat);

    // Fine longitudinal machining scratches and mottled oxide microtexture.
    float grain = noise2(vec2(p.x*1.6,p.y*0.038));
    float micro = hash(floor(p));
    float mottling = fbm(p/5.5);
    float scratch = smoothstep(0.80,0.98,noise2(vec2(p.x*2.2,p.y*0.014)));
    float soot = smoothstep(0.58,0.88,fbm(p/13.0));
    col *= 0.80+0.27*mottling+0.12*grain-0.28*soot;
    col += vec3(0.045)*(micro-0.5)+vec3(0.065)*scratch;

    // Cylindrical steel highlight and darkened sides.
    float x = uv.x*2.0-1.0;
    float curvature = sqrt(max(0.0,1.0-x*x*0.85));
    float specular = exp(-pow((uv.x-0.31)/0.17,2.0));
    col *= 0.65+0.42*curvature;
    col += vec3(0.23,0.25,0.28)*specular*(0.62+0.38*grain);
    float edge = 1.0-smoothstep(0.2,1.8,abs(sdf+1.0));
    col += edge*vec3(0.12,0.13,0.15)*(1.0-uv.x*0.6);
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(clamp(col,0.0,1.0)*alpha,alpha);
}
