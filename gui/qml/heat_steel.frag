#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float grainStrength;
    float chaos;
    float curvature;
    float roughness;
    float anisotropy;
    float lightX;
    float lightY;
    float lightPower;
    vec2 panelSize;
    vec4 metalColor;
    float materialMode;
} ubuf;

float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float noise2(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p) {
    return 0.53*noise2(p)+0.27*noise2(p*2.03+17.0)
         +0.13*noise2(p*4.11+31.0)+0.07*noise2(p*8.17+53.0);
}
vec3 crystal(vec2 uv, vec2 size, vec3 base, vec3 l, vec3 n, float diamond) {
    // One elongated cut gemstone: a single table and continuous bevels.
    // Work in physical panel units so the narrow panel is not tiled.
    float unit = max(1.0,min(size.x,size.y));
    vec2 p = (uv-0.5)*size/unit;
    vec2 halfSize = size/(2.0*unit);
    vec2 dist = halfSize-abs(p);
    float bevel = mix(0.13,0.23,ubuf.curvature);
    float edgeDist = min(dist.x,dist.y);
    float face = smoothstep(0.0,bevel,edgeDist);
    float sx = sign(p.x), sy = sign(p.y);
    // Four polished bevels, joined continuously at the corners.
    float wx = 1.0-smoothstep(bevel-0.007,bevel+0.007,dist.x);
    float wy = 1.0-smoothstep(bevel-0.007,bevel+0.007,dist.y);
    vec3 fn = normalize(vec3(sx*wx*0.88,sy*wy*0.88,
                            1.0-0.44*max(wx,wy))
                        + vec3(n.x*0.12,0.0,0.0));
    vec3 view = vec3(0,0,1);
    float ior = mix(1.58,2.42,diamond);
    vec3 ray = refract(-view,fn,1.0/ior);
    vec2 offset = ray.xy*0.20;
    // Broad internal reflections through the same body, not independent chips.
    vec2 inside = uv+offset*unit/size;
    float broad = fbm(inside*vec2(2.4,4.0)+vec2(3.0,7.0));
    float sweep = exp(-pow((inside.x-0.30-0.19*sin(inside.y*3.1)
                           -0.15*(ubuf.lightX-0.5))*4.8,2.0));
    float back = exp(-pow((inside.x-0.76+0.13*inside.y)*7.0,2.0));
    float thickness = mix(0.32,1.36,face)+0.22*broad;
    vec3 absorption = -log(clamp(base,vec3(0.025),vec3(0.98)));
    vec3 transmission = exp(-absorption*thickness);
    float internal = 0.30+0.58*sweep+0.25*back+0.26*broad;
    vec3 c = transmission*internal*(0.48+0.52*ubuf.lightPower);
    // Fine, sparse inclusions suspended inside the colored stone.
    vec2 ip = inside*vec2(5.5,9.0);
    float cloud = fbm(ip+vec2(fbm(ip*0.6),fbm(ip*0.6+21.0))*1.6);
    float inclusion = smoothstep(0.61,0.83,cloud)
                      *ubuf.chaos*min(ubuf.grainStrength,1.5)*(1.0-diamond);
    c *= 1.0-0.22*inclusion;
    c += transmission*inclusion*0.075;
    // Fresnel reflection of a broad virtual studio light.
    float f0 = pow((ior-1.0)/(ior+1.0),2.0);
    float fresnel = f0+(1.0-f0)*pow(1.0-max(dot(fn,view),0.0),5.0);
    vec3 h = normalize(l+view);
    float polish = pow(max(dot(fn,h),0.0),mix(100.0,12.0,ubuf.roughness));
    float ribbon = exp(-pow((uv.x-ubuf.lightX+0.13*(uv.y-ubuf.lightY))*6.0,2.0));
    c += vec3(0.88,0.96,1.0)*fresnel*(0.08+0.40*ribbon)*ubuf.lightPower;
    c += vec3(0.90,0.97,1.0)*polish*mix(0.13,0.53,max(wx,wy))*ubuf.lightPower;
    // Thin polished perimeter and a single table/bevel junction.
    float junction = 1.0-smoothstep(0.0015,0.007,abs(edgeDist-bevel));
    float rim = 1.0-smoothstep(0.002,0.020,edgeDist);
    c += mix(transmission,vec3(1),0.38)*(0.10*junction+0.24*rim)*ubuf.lightPower;
    // A restrained spectral fringe for the diamond version only.
    vec3 spectrum = 0.5+0.5*cos(6.28318*(uv.y*0.85+uv.x*0.45
                    +ubuf.lightX*0.25+vec3(0.0,0.33,0.67)));
    c += spectrum*diamond*(junction*0.14+polish*max(wx,wy)*0.28)*ubuf.lightPower;
    return c;
}
vec3 amber(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p = uv*size/65.0;
    float cloud = fbm(p+vec2(fbm(p*0.8),fbm(p*0.7+12.0))*2.0);
    float veins = pow(0.5+0.5*sin(p.y*1.6+fbm(p*1.3)*9.0),8.0);
    vec2 bp = uv*size/21.0;
    vec2 cell = floor(bp);
    vec2 center = vec2(0.2)+0.6*vec2(hash(cell+4.0),hash(cell+18.0));
    float d = length(fract(bp)-center);
    float r = mix(0.035,0.15,hash(cell+43.0));
    float bubble = (1.0-smoothstep(0.02,0.055,abs(d-r)))*step(0.72,hash(cell));
    float dark = (1.0-smoothstep(r,r+0.035,d))*step(0.72,hash(cell));
    float diffuse = max(dot(n,l),0.0);
    float shine = pow(max(dot(n,normalize(l+vec3(0,0,1))),0.0),
                      mix(80.0,8.0,ubuf.roughness));
    vec3 c = mix(vec3(0.23,0.055,0.006),vec3(0.99,0.61,0.085),
                 smoothstep(0.14,0.78,cloud+0.11*veins));
    c *= (0.50+0.70*diffuse*ubuf.lightPower)*(1.0-0.50*dark*ubuf.grainStrength);
    c += vec3(0.95,0.62,0.16)*bubble*0.24*ubuf.grainStrength;
    c += vec3(1.0,0.88,0.56)*shine*0.52*ubuf.lightPower;
    return c;
}
// Fine natural flax twine: nearly longitudinal fibers, slight twists and slubs.
float flaxCenter(float id,float y,float pitch) {
    return (id+0.5)*pitch
        +(noise2(vec2(id*1.73+8.0,y/43.0))-0.5)*pitch*0.23
        +(noise2(vec2(id*2.7+19.0,y/12.0))-0.5)*pitch*0.07;
}
float flaxRadius(float id,float y,float pitch) {
    return pitch*(0.46+0.13*(noise2(vec2(id*3.1,y/20.0))-0.5)
        +0.06*(noise2(vec2(id*7.0,y/5.5))-0.5));
}
// Random individual fibers, with tapered ends and shallow curved paths.
// Neighboring cells are included so the strands do not end at grid boundaries.
// Long flax hairs are mostly axial; angora has many more, softer wandering hairs.
float textileHairs(vec2 p,float wool) {
    vec2 spacing=mix(vec2(5.5,19.0),vec2(4.0,12.0),wool);
    vec2 cell=floor(p/spacing);
    float hairs=0.0;
    for(int j=-2;j<=2;++j) {
        for(int i=-1;i<=1;++i) {
            vec2 id=cell+vec2(float(i),float(j));
            vec2 seed=id+vec2(137.0,53.0)*wool;
            float rnd=hash(seed+17.0);
            if(rnd>mix(0.40,0.12,wool)) {
                vec2 root=(id+vec2(hash(seed+2.0),hash(seed+5.0)))*spacing;
                float lengthY=mix(8.0,25.0,hash(seed+7.0));
                if(wool>0.5) lengthY=mix(7.0,22.0,hash(seed+7.0));
                float dy=p.y-root.y;
                float t=dy/lengthY+0.5;
                if(t>0.0 && t<1.0) {
                    float lean=(hash(seed+11.0)-0.5)*mix(4.2,7.0,wool);
                    float bend=(hash(seed+19.0)-0.5)*mix(3.0,6.0,wool);
                    float cx=root.x+lean*(t-0.5)+bend*sin(t*3.141593);
                    float d=abs(p.x-cx);
                    float fade=smoothstep(0.0,0.22,t)*(1.0-smoothstep(0.65,1.0,t));
                    float width=mix(0.24,0.52,hash(seed+29.0));
                    float strand=1.0-smoothstep(width*0.30,width+mix(0.32,0.68,wool),d);
                    hairs=max(hairs,strand*fade*mix(0.25,0.75,hash(seed+41.0)));
                }
            }
        }
    }
    return hairs;
}
vec3 linen(vec2 uv,vec2 size,vec3 l,vec3 n) {
    vec2 p=uv*size;
    float pitch=mix(8.0,13.0,ubuf.chaos);
    float id=floor(p.x/pitch), cord=id;
    float best=1e5;
    for(int k=-1;k<=1;++k) {
        float candidate=id+float(k);
        float d=abs(p.x-flaxCenter(candidate,p.y,pitch));
        if(d<best) { best=d; cord=candidate; }
    }
    float radius=flaxRadius(cord,p.y,pitch);
    float x=(p.x-flaxCenter(cord,p.y,pitch))/radius;
    float rag=(noise2(vec2(p.x*0.7,p.y*0.85))-0.5)*0.10;
    float body=1.0-smoothstep(0.91,1.12,abs(x)+rag);
    float xc=clamp(x,-0.999,0.999);
    float z=sqrt(max(0.0,1.0-xc*xc));
    // The twist is shallow and irregular: no thick diagonal rope seams.
    float phase=asin(xc)*2.1+p.y*0.038
       +(noise2(vec2(cord*2.3,p.y/37.0))-0.5)*1.3;
    float flow=p.x*1.6+p.y*0.12+0.9*sin(phase)
        +(noise2(vec2(cord*4.3,p.y/11.0))-0.5)*0.8;
    float bundle=noise2(vec2(flow,p.y/25.0));
    float fiber=noise2(vec2(flow*2.7,p.y/9.0));
    float slub=noise2(vec2(cord*2.4,p.y/5.0));
    float ridge=(bundle-0.5)*0.10+(fiber-0.5)*0.045;
    vec3 fn=normalize(vec3(xc*0.57+ridge,0.035*sin(phase),0.55+0.45*z)
                   +vec3(n.x*0.12,0,0));
    float diffuse=max(dot(fn,l),0.0);
    vec3 flax=mix(vec3(0.59,0.54,0.43),vec3(0.91,0.86,0.73),
         clamp(0.43+0.23*hash(vec2(cord,21.0))+0.23*bundle+0.12*slub,0.0,1.0));
    vec3 c=flax*(0.58+0.45*diffuse*ubuf.lightPower)*(0.76+0.24*z);
    c+=vec3((fiber-0.5)*0.12+(hash(floor(p))-0.5)*0.027)*ubuf.grainStrength;
    // The reference is tightly packed pale twine; gaps are soft, not black trenches.
    vec3 gap=vec3(0.30,0.27,0.21)*(0.75+0.25*ubuf.lightPower);
    c=mix(gap,c,body);
    float hair=clamp(textileHairs(p,0.0)*(0.35+0.55*ubuf.grainStrength),0.0,0.8);
    return mix(c,vec3(0.94,0.88,0.76)*(0.80+0.20*ubuf.lightPower),hair);
}
vec3 angora(vec2 uv,vec2 size,vec3 l,vec3 n) {
    vec2 p=uv*size;
    // Soft ivory yarn with barely visible cores beneath a fluffy fiber halo.
    float pitch=mix(12.0,20.0,ubuf.chaos);
    float drift=(noise2(vec2(p.x/33.0,p.y/30.0))-0.5)*3.3;
    float row=(p.x+drift)/pitch;
    float x=fract(row)*2.0-1.0;
    float z=sqrt(max(0.0,1.0-x*x));
    float cloud=fbm(vec2(p.x/8.0,p.y/18.0));
    float tuft=fbm(vec2(p.x/3.5,p.y/7.0)+cloud*1.5);
    float fleecy=noise2(vec2(p.x*1.25+p.y*0.14,p.y/4.0));
    vec3 fn=normalize(vec3(x*0.23,0.07*(tuft-0.5),1.0)+vec3(n.x*0.18,0,0));
    float diffuse=max(dot(fn,l),0.0);
    vec3 cream=mix(vec3(0.64,0.60,0.55),vec3(0.97,0.95,0.90),
                   clamp(0.38+0.46*cloud+0.22*tuft,0.0,1.0));
    vec3 c=cream*(0.66+0.38*diffuse*ubuf.lightPower)*(0.90+0.10*z);
    c+=vec3((fleecy-0.5)*0.055)*ubuf.grainStrength;
    // Wide matte scattering plus long individual hairs, not a glossy rope.
    float halo=textileHairs(p,1.0);
    float fine=textileHairs(p*1.45+vec2(31.0,17.0),1.0);
    float hairs=clamp((halo*0.75+fine*0.38)*(0.6+0.4*ubuf.grainStrength),0.0,0.85);
    float grazing=pow(1.0-max(dot(fn,vec3(0,0,1)),0.0),1.5);
    vec3 soft=vec3(0.99,0.97,0.93)*(0.82+0.18*ubuf.lightPower);
    return mix(c,soft,clamp(hairs+grazing*0.15,0.0,0.9));
}
vec3 frost(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p = uv*size;
    float fine = noise2(p*0.85);
    float coarse = fbm(p/13.0);
    float ice = pow(max(0.0,1.0-abs(noise2(p/7.0)-0.5)*2.0),6.0);
    // Simulated diffuse transmission over an imaginary background.
    float glow = exp(-dot((uv-vec2(ubuf.lightX,ubuf.lightY))*vec2(2.0,1.3),
                          (uv-vec2(ubuf.lightX,ubuf.lightY))*vec2(2.0,1.3))*1.6);
    float diffuse = max(dot(n,l),0.0);
    vec3 c = mix(vec3(0.24,0.34,0.39),vec3(0.76,0.88,0.91),
                 clamp(0.35+glow*0.42*ubuf.lightPower+coarse*0.20,0.0,1.0));
    c *= 0.72+0.28*diffuse;
    c += vec3((fine-0.5)*0.18+ice*0.09)*ubuf.grainStrength;
    return c;
}

// Shared height-to-normal approximation. Derivatives are in screen pixels.
// Grain intensity controls micro-relief; curvature controls larger relief.
vec3 reliefNormal(vec3 n, float height, float strength) {
    return normalize(n + vec3(-dFdx(height)*strength,-dFdy(height)*strength,0.0));
}
float lambert(vec3 n, vec3 l) {
    return max(dot(n,l),0.0);
}
float gloss(vec3 n, vec3 l, float exponent) {
    return pow(max(dot(n,normalize(l+vec3(0,0,1))),0.0),exponent);
}
vec3 heatSteel(vec2 uv, vec2 size, vec3 l, vec3 n, float grain) {
    // Smooth oxide-thickness bands; interference-inspired color, not paint.
    vec2 p = uv*size/140.0;
    float oxide = 0.12+0.54*uv.y+0.19*uv.x+
          (fbm(p*1.8)-0.5)*0.44*ubuf.chaos;
    float view = max(dot(n,vec3(0,0,1)),0.0);
    float t = clamp(oxide+0.09*(1.0-view),0.0,1.0);
    vec3 tint = mix(vec3(0.68,0.48,0.20),vec3(0.57,0.23,0.13),smoothstep(0.12,0.32,t));
    tint = mix(tint,vec3(0.38,0.15,0.48),smoothstep(0.30,0.48,t));
    tint = mix(tint,vec3(0.10,0.26,0.66),smoothstep(0.46,0.65,t));
    tint = mix(tint,vec3(0.12,0.55,0.53),smoothstep(0.64,0.87,t));
    vec3 steel = mix(vec3(0.29,0.31,0.34),tint,0.78);
    float shine = gloss(n,l,mix(70.0,6.0,ubuf.roughness));
    return steel*(0.32+0.80*lambert(n,l)*ubuf.lightPower)
         +mix(tint,vec3(0.90),0.65)*shine*0.42*ubuf.lightPower
         +vec3(grain*ubuf.grainStrength*0.55);
}
vec3 carbon(vec2 uv, vec2 size, vec3 l, vec3 n) {
    // 2x2 twill weave with directional filament reflections.
    vec2 p=uv*size/mix(8.0,15.0,ubuf.chaos);
    vec2 cell=floor(p), f=fract(p);
    float vertical=step(2.0,mod(cell.x+cell.y,4.0));
    float crosswise=mix(f.y,f.x,vertical);
    float along=mix(f.x,f.y,vertical);
    float x=crosswise*2.0-1.0;
    float z=sqrt(max(0.0,1.0-x*x));
    float gap=smoothstep(0.025,0.10,min(crosswise,1.0-crosswise));
    float fibers=0.5+0.5*cos(crosswise*6.283185*7.0);
    float joints=smoothstep(0.0,0.09,min(along,1.0-along));
    vec3 fn=normalize(n+vec3(vertical*x*0.85,(1.0-vertical)*x*0.85,0.0));
    float refl=gloss(fn,l,mix(45.0,7.0,ubuf.roughness));
    vec3 c=vec3(0.095,0.103,0.115)*(0.55+0.45*z)
          *(0.55+0.6*lambert(fn,l)*ubuf.lightPower);
    c+=vec3(0.34,0.37,0.40)*refl*ubuf.lightPower*(0.45+0.55*fibers);
    c+=vec3((fibers-0.5)*0.035)*ubuf.grainStrength;
    return mix(vec3(0.025),c,gap*(0.76+0.24*joints));
}
vec3 agedWood(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p=uv*size;
    vec2 q=vec2(p.x/28.0,p.y/160.0);
    float warp=fbm(q*1.2)*3.2*ubuf.chaos;
    float knots=fbm(vec2(p.x/46.0,p.y/85.0)+12.0);
    float rings=0.5+0.5*sin((q.x+warp+knots*0.7)*6.283185);
    float latewood=pow(rings,10.0);
    float fissure=smoothstep(0.78,0.93,noise2(vec2(p.x/2.5+warp,p.y/68.0)));
    float grain=noise2(vec2(p.x/1.6+warp,p.y/27.0));
    float relief=(latewood*0.45+fissure*0.8)*ubuf.grainStrength;
    vec3 fn=reliefNormal(n,-relief,2.4);
    vec3 c=mix(vec3(0.22,0.125,0.062),vec3(0.56,0.39,0.23),0.35+0.5*knots);
    c*=1.0-0.34*latewood-0.53*fissure;
    c+=vec3((grain-0.5)*0.10)*ubuf.grainStrength;
    return c*(0.46+0.65*lambert(fn,l)*ubuf.lightPower)
        +vec3(0.06)*gloss(fn,l,9.0)*ubuf.lightPower;
}
vec3 marble(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p=uv*size/100.0;
    float warp=fbm(p*1.4+vec2(fbm(p),fbm(p+11.0))*2.5);
    float line=p.x*0.78+p.y*0.42+warp*2.3*ubuf.chaos;
    float v=abs(sin(line*3.141593));
    float veins=1.0-smoothstep(0.025,0.17,v);
    float feather=1.0-smoothstep(0.08,0.45,v);
    float cloud=fbm(p*2.5+4.0);
    vec3 c=mix(vec3(0.52,0.55,0.56),vec3(0.91,0.88,0.82),cloud);
    c=mix(c,vec3(0.27,0.30,0.32),feather*0.30);
    c=mix(c,vec3(0.11,0.14,0.16),clamp(veins*ubuf.grainStrength*0.85,0.0,1.0));
    return c*(0.54+0.55*lambert(n,l)*ubuf.lightPower)
         +vec3(0.25)*gloss(n,l,mix(80.0,12.0,ubuf.roughness))*ubuf.lightPower;
}
// Voronoi mineral grains with irregular polygonal boundaries.
vec3 mineralCell(vec2 p) {
    vec2 cell=floor(p), f=fract(p);
    float first=10.0, second=10.0, mineral=0.0;
    for(int y=-1;y<=1;++y) {
        for(int x=-1;x<=1;++x) {
            vec2 k=vec2(float(x),float(y));
            vec2 id=cell+k;
            vec2 seed=vec2(hash(id+9.0),hash(id+37.0));
            vec2 r=k+mix(vec2(0.5),seed,0.83)-f;
            float d=dot(r,r);
            if(d<first) { second=first; first=d; mineral=hash(id+71.0); }
            else if(d<second) { second=d; }
        }
    }
    return vec3(sqrt(first),sqrt(second)-sqrt(first),mineral);
}
vec3 granite(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p=uv*size/mix(5.0,11.0,ubuf.chaos);
    vec3 cell=mineralCell(p);
    vec3 c=cell.z<0.24?vec3(0.10,0.11,0.12):
          (cell.z<0.55?vec3(0.55,0.51,0.47):
          (cell.z<0.77?vec3(0.77,0.67,0.59):vec3(0.83,0.84,0.81)));
    float micro=noise2(p*8.0);
    c*=0.80+0.27*micro;
    c*=0.76+0.24*smoothstep(0.0,0.10,cell.y);
    vec3 fn=reliefNormal(n,micro,0.48*ubuf.grainStrength);
    float sparkle=step(0.72,cell.z)*pow(micro,9.0);
    return c*(0.43+0.68*lambert(fn,l)*ubuf.lightPower)
         +vec3(0.30)*sparkle*gloss(fn,l,12.0)*ubuf.lightPower;
}
vec3 volcanic(vec2 uv, vec2 size, vec3 l, vec3 n, float andesite) {
    vec2 p=uv*size;
    float coarse=fbm(p/23.0);
    float fine=noise2(p/2.0);
    float pits=1.0-smoothstep(0.12,0.34,mineralCell(p/8.0).x);
    float feldspar=smoothstep(0.73,0.87,noise2(p/3.5+22.0));
    float relief=coarse*1.4+fine*0.42-pits*0.75*(1.0-andesite*0.65);
    vec3 fn=reliefNormal(n,relief,1.8*ubuf.grainStrength);
    vec3 dark=mix(vec3(0.085,0.093,0.101),vec3(0.28,0.29,0.28),andesite);
    vec3 pale=mix(vec3(0.27,0.28,0.29),vec3(0.48,0.47,0.43),andesite);
    vec3 c=mix(dark,pale,coarse);
    c*=1.0-pits*0.46*(1.0-andesite*0.70);
    c+=vec3(0.22,0.21,0.19)*feldspar*andesite*ubuf.grainStrength;
    return c*(0.40+0.77*lambert(fn,l)*ubuf.lightPower);
}
vec3 roughTitanium(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p=uv*size;
    float pits=1.0-smoothstep(0.1,0.42,mineralCell(p/5.5).x);
    float noise=fbm(p/3.1);
    float relief=noise*0.85-pits*0.65;
    vec3 fn=reliefNormal(n,relief,2.1*ubuf.grainStrength);
    vec3 c=mix(vec3(0.27,0.30,0.34),vec3(0.60,0.63,0.66),noise);
    c*=1.0-0.25*pits;
    return c*(0.38+0.65*lambert(fn,l)*ubuf.lightPower)
        +vec3(0.36,0.39,0.43)*gloss(fn,l,mix(34.0,5.0,ubuf.roughness))*ubuf.lightPower;
}
float duneHeight(vec2 p) {
    // Rounded asymmetric dunes, with small wind ripples over their crests.
    float bend=fbm(p*0.70+vec2(4.0,9.0));
    float phase=p.y*2.8+p.x*0.67+bend*3.1*ubuf.chaos;
    float ridge=0.5+0.5*sin(phase+0.28*sin(phase));
    float dune=pow(ridge,1.65)*(0.60+0.40*fbm(p*0.47));
    float ripple=0.5+0.5*sin(phase*7.5+fbm(p*3.0)*1.6);
    return dune*mix(0.40,2.4,ubuf.curvature)+ripple*0.085;
}
vec3 brickDesert(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 px=uv*size;
    vec2 p=px/mix(20.0,48.0,ubuf.chaos);
    float height=duneHeight(p);
    vec3 fn=reliefNormal(normalize(mix(vec3(0,0,1),n,0.25)),height,12.0);
    float dust=hash(floor(px));
    float micro=noise2(px*0.7);
    float hue=fbm(p*1.3);
    vec3 c=mix(vec3(0.45,0.14,0.075),vec3(0.82,0.38,0.22),hue);
    c+=vec3(0.16,0.085,0.045)*(dust-0.5)*ubuf.grainStrength;
    c*=0.88+0.24*micro;
    float diffuse=lambert(fn,l);
    // Matte granular surface: no specular term.
    return c*(0.30+0.86*diffuse*ubuf.lightPower)
        *(0.84+0.16*smoothstep(0.05,0.65,height));
}

void main() {
    vec2 uv = qt_TexCoord0;
    vec2 size = max(ubuf.panelSize, vec2(1));
    float radius = min(14.0, min(size.x,size.y)*0.45);
    vec2 q = abs((uv-0.5)*size) - size*0.5 + radius;
    float sdf = length(max(q,0.0)) + min(max(q.x,q.y),0.0)-radius;
    float coverage = 1.0-smoothstep(-0.7,0.7,sdf);

    float columns = max(8.0, size.x*0.36);
    float warp = (noise2(vec2(uv.x*4.0,uv.y*8.0))-0.5)*3.0*ubuf.chaos;
    float x = uv.x*columns + warp;
    float y = uv.y*max(3.0,size.y/120.0);
    float grain = (noise2(vec2(x,y*ubuf.chaos+0.1))-0.5)*0.55
                + (noise2(vec2(x*2.7,y*2.0*ubuf.chaos+12.0))-0.5)*0.25
                + (noise2(vec2(x*6.2,y*4.0*ubuf.chaos+31.0))-0.5)*0.12;
    float angle = (uv.x*2.0-1.0)*ubuf.curvature*1.35;
    vec3 n = normalize(vec3(sin(angle),0.0,cos(angle)));
    // A broad light plus anisotropic specular highlight, not full PBR.
    vec3 l = normalize(vec3((ubuf.lightX-uv.x)*1.8,
                           (ubuf.lightY-uv.y)*0.85,0.95));
    vec3 h = normalize(l+vec3(0,0,1));
    vec3 tangent = normalize(vec3(n.z,0,-n.x));
    float ax = mix(0.10,0.62,ubuf.roughness);
    float ay = mix(ax,max(0.045,ax*0.20),ubuf.anisotropy);
    float hx = dot(h,tangent)/ax, hy = h.y/ay;
    float specular = exp(-(hx*hx+hy*hy));
    float diffuse = max(dot(n,l),0.0);
    vec3 base = ubuf.metalColor.rgb;
    vec3 col = base*(0.39+0.61*diffuse*ubuf.lightPower)
             + vec3(0.30)*specular*ubuf.lightPower
             + vec3(grain*ubuf.grainStrength);
    if (ubuf.materialMode > 0.5 && ubuf.materialMode < 2.5)
        col = crystal(uv,size,base,l,n,step(1.5,ubuf.materialMode));
    else if (ubuf.materialMode > 2.5 && ubuf.materialMode < 3.5)
        col = amber(uv,size,l,n);
    else if (ubuf.materialMode > 3.5 && ubuf.materialMode < 4.5)
        col = linen(uv,size,l,n);
    else if (ubuf.materialMode > 4.5 && ubuf.materialMode < 5.5)
        col = frost(uv,size,l,n);
    else if (ubuf.materialMode < 6.5 && ubuf.materialMode > 5.5)
        col = heatSteel(uv,size,l,n,grain);
    else if (ubuf.materialMode > 6.5 && ubuf.materialMode < 7.5)
        col = carbon(uv,size,l,n);
    else if (ubuf.materialMode > 7.5 && ubuf.materialMode < 8.5)
        col = agedWood(uv,size,l,n);
    else if (ubuf.materialMode > 8.5 && ubuf.materialMode < 9.5)
        col = marble(uv,size,l,n);
    else if (ubuf.materialMode > 9.5 && ubuf.materialMode < 10.5)
        col = granite(uv,size,l,n);
    else if (ubuf.materialMode > 10.5 && ubuf.materialMode < 11.5)
        col = volcanic(uv,size,l,n,0.0);
    else if (ubuf.materialMode > 11.5 && ubuf.materialMode < 12.5)
        col = roughTitanium(uv,size,l,n);
    else if (ubuf.materialMode > 12.5 && ubuf.materialMode < 13.5)
        col = volcanic(uv,size,l,n,1.0);
    else if (ubuf.materialMode > 13.5 && ubuf.materialMode < 14.5)
        col = brickDesert(uv,size,l,n);
    else if (ubuf.materialMode > 14.5)
        col = angora(uv,size,l,n);
    col *= 1.0 - 0.14*pow(abs(uv.x*2.0-1.0),5.0)*ubuf.curvature;
    col = clamp(col,0.0,1.0);
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(col*alpha,alpha);
}
