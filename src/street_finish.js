// SPDX-License-Identifier: CC0-1.0
// Original procedural finishes for the Ground and Foliage materials exported
// by scripts/street_kit.py. UVs are metres, the vertex alpha is a finish code
// in tenths. No image files, so nothing extra is downloaded or kept in memory.
// Joint sizes, grain and leaf shapes are illustrative.

const shared=`
varying vec2 vSpot;
varying float vFinish;
float hash21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 hash22(vec2 p){float n=hash21(p);return vec2(n,hash21(p+n+17.3));}
float value(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),mix(hash21(i+vec2(0,1)),hash21(i+vec2(1,1)),f.x),f.y);
}
// Each octave fades out before it gets smaller than a pixel.
float grain(vec2 p,float scale,float px){return (value(p/scale)-.5)*(1.-smoothstep(.35,1.1,px/scale));}
// Sparse fallen leaves. Returns coverage and a tone.
vec2 litter(vec2 p,float unit,float share,float px){
  vec2 cell=floor(p/unit),off=hash22(cell)*.6+.2,e=fract(p/unit)-off;
  float t=hash21(cell+9.)*6.28;
  e=mat2(cos(t),-sin(t),sin(t),cos(t))*e*unit;
  float leaf=1.-smoothstep(.8,1.,length(e/vec2(.040,.018)));
  return vec2(leaf*step(1.-share,hash21(cell+4.))*(1.-smoothstep(.012,.05,px)),hash21(cell+2.));
}
`

const ground=`
float bump=0.;
{
  float code=floor(vFinish*20.+.5)*.5;
  vec2 p=vSpot;
  float px=max(length(dFdx(p)),length(dFdy(p)));
  float wear=grain(p,2.7,px)*.10+grain(p+31.,.62,px)*.07;
  float fine=grain(p,.021,px)*.16+grain(p+7.,.055,px)*.09;
  // Weathering on hard floors: broad damp patches, dark spots and dirt at joints.
  float damp=grain(p+53.,1.15,px)*.15+grain(p+91.,5.3,px)*.16;
  float spots=-.16*smoothstep(.66,.84,value(p*1.35+17.))*(1.-smoothstep(.25,.8,px))
    -.15*smoothstep(.74,.95,value(p*9.+3.))*(1.-smoothstep(.03,.10,px));
  vec3 tint=diffuseColor.rgb;
  if(code>6.2&&code<6.8) {
    // Herringbone brick, two to one, turned 45 degrees to the street.
    const float B=.105;
    vec2 q=mat2(.70711,-.70711,.70711,.70711)*p/B;
    vec2 c=floor(q);float k=mod(c.x-c.y,4.);
    // Cells 0 and 1 share a brick along x, cells 2 and 3 one along y.
    vec2 brick_=k<.5?c:k<1.5?c-vec2(1,0):k<2.5?c-vec2(0,1):c;
    vec2 size=k<1.5?vec2(2,1):vec2(1,2),e=q-brick_;
    vec2 gap=min(e,size-e)*B;
    float d=min(gap.x,gap.y),soft=1.-smoothstep(.025,.10,px);
    float line=(1.-smoothstep(.003,.003+max(px,.003),d))*soft;
    tint*=1.+(hash21(brick_+(k<1.5?0.:53.))-.5)*.34*soft+wear+damp+spots+fine*.8;
    tint*=mix(1.,.55,line*min(1.,.03/max(px,.001)));
    bump=-line*.006+fine*.004;
  } else if(code>5.2&&code<5.8) {
    // Clay barrel tiles. Rows of channels run down the slope, v uphill.
    float s=p.x/.21,round_=abs(sin(s*3.14159)),course=fract(p.y/.34+.5*hash21(vec2(floor(s),3.)));
    float soft=1.-smoothstep(.05,.17,px);
    tint*=1.+(hash21(vec2(floor(s),floor(p.y/.34+.5*hash21(vec2(floor(s),3.)))))-.5)*.36*soft+wear*1.4+damp*1.3+spots*1.4;
    tint*=mix(1.,.45+.62*round_,soft);
    tint*=1.-.38*(1.-smoothstep(0.,.10+px,course))*soft;
    bump=round_*.05*soft;
  } else if(code>4.2&&code<4.8) {
    // Corrugated sheet with lapped ends, screws and rust bleeding from laps.
    float soft=1.-smoothstep(.02,.07,px),rib=.5+.5*sin(p.x*78.54);
    float lap=fract(p.y/2.4);
    float rust=smoothstep(.56,.84,value(p*vec2(1.7,.5)+3.)*.7+value(p*7.)*.3+.14*(1.-smoothstep(0.,.25,lap)));
    tint=mix(tint,vec3(.17,.075,.035),rust*.42);
    tint*=1.+wear+damp+(rib-.5)*.34*soft+(hash21(vec2(floor(p.x/.8),floor(p.y/2.4)))-.5)*.14;
    tint*=1.-.3*(1.-smoothstep(0.,.02+px,lap))*(1.-smoothstep(.1,.5,px));
    bump=rib*.014*soft;
  } else if(code>3.2&&code<3.8) {
    // Coral and river stone rubble in lime mortar, with brick courses.
    vec2 q=p/vec2(.34,.24);q.x+=.4*value(vec2(floor(q.y)*3.1,1.));
    vec2 cell=floor(q);float near1=9.,near2=9.,id=0.;
    for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){
      vec2 c=cell+vec2(i,j);float l=length(q-c-.18-hash22(c)*.64);
      if(l<near1){near2=near1;near1=l;id=hash21(c+5.);}else near2=min(near2,l);
    }
    float soft=1.-smoothstep(.05,.2,px),joint=(1.-smoothstep(.03,.13,near2-near1))*soft;
    vec3 rock=id<.22?vec3(.25,.115,.07):id<.5?tint*.66:id<.8?tint:tint*1.22;
    tint=mix(tint,mix(rock,tint*vec3(1.05,1.02,.95),joint),soft)*(1.+wear*1.5+damp+spots+fine);
    bump=-joint*.03+fine*.01;
  } else if(code>5.5&&code<7.5) {
    // Grey pavers or small blocks in running bond, along the street.
    vec2 size=code>6.5?vec2(.40,.20):vec2(.20,.10);
    float row=floor(p.y/size.y);
    vec2 q=vec2(p.x/size.x+.5*mod(row,2.),p.y/size.y);
    vec2 cell=floor(q),f=fract(q);
    vec2 gap=min(f,1.-f)*size;
    float d=min(gap.x,gap.y),joint=code>6.5?.005:.003;
    float soft=1.-smoothstep(size.y*.25,size.y*.9,px);
    float line=(1.-smoothstep(joint,joint+max(px,.003),d))*soft;
    tint*=1.+(hash21(cell)-.5)*.24*soft+wear+damp+spots+fine*.8;
    tint*=1.-.13*(1.-smoothstep(0.,.05,d))*soft;
    tint*=mix(1.,.58,line*min(1.,.03/max(px,.001)));
    bump=-line*.006*soft+fine*.004;
  } else if(code>7.5&&code<8.5) {
    // Poured roadway: transverse tining, slab joints and tyre polish.
    float groove=sin(p.x*157.)*(1.-smoothstep(.004,.012,px));
    vec2 j=abs(fract(p/vec2(4.5,3.4)+.5)-.5)*vec2(4.5,3.4);
    float line=1.-smoothstep(.006,.006+max(px,.006),min(j.x,j.y));
    tint*=1.+wear*1.3+damp+spots+fine*.7+groove*.02+(hash21(floor(p/vec2(4.5,3.4)+.5))-.5)*.10;
    // Tyre tracks polish the middle of each lane.
    tint*=1.-.07*smoothstep(.55,.95,cos(p.y*3.7))*(1.-smoothstep(.4,1.2,px));
    tint*=mix(1.,.70,line*min(1.,.016/max(px,.001)));
    bump=groove*.0004-line*.004;
  } else if(code>8.5&&code<9.5) {
    float stone=grain(p,.012,px)*.34+grain(p+3.,.03,px)*.2;
    tint*=1.+wear+damp+spots+stone;
    bump=stone*.006;
  } else if(code>4.5&&code<5.5) {
    // Broomed concrete walk with tooled 1.5 m panels.
    float broom=(value(vec2(p.x*6.,p.y*260.))-.5)*(1.-smoothstep(.003,.012,px));
    vec2 j=abs(fract(p/1.5+.5)-.5)*1.5;
    float line=1.-smoothstep(.006,.006+max(px,.005),min(j.x,j.y));
    float soft=1.-smoothstep(.15,.6,px);
    tint*=1.+wear*1.2+damp+spots+fine*.7+broom*.10+(hash21(floor(p/1.5+.5))-.5)*.13*soft;
    tint*=1.-.12*(1.-smoothstep(0.,.10,min(j.x,j.y)))*soft;
    tint*=mix(1.,.68,line*soft*min(1.,.016/max(px,.001)));
    vec2 fall=litter(p,.34,.22,px);
    tint=mix(tint,mix(vec3(.24,.13,.05),vec3(.33,.27,.08),fall.y),fall.x*.85);
    bump=broom*.0008-line*.005;
  } else if(code>3.5&&code<4.5) {
    // Lawn: clumps, mown blades and thin dry patches.
    float clump=grain(p,.34,px)*.36+grain(p+11.,1.9,px)*.30;
    // Two crossed sets of blades and a coarser tuft, each gone before it reaches pixel size.
    vec2 q1=mat2(.87,.49,-.49,.87)*p,q2=mat2(.77,-.64,.64,.77)*p;
    float blade=(value(q1*vec2(120.,30.))+value(q2*vec2(110.,28.)+19.)-1.)*(1.-smoothstep(.002,.007,px))
      +(value(q1*vec2(34.,15.)+5.)+value(q2*vec2(30.,13.)+41.)-1.)*.6*(1.-smoothstep(.008,.026,px));
    float dry=smoothstep(.60,.86,value(p*.43+5.)*.7+value(p*1.7)*.3);
    tint*=1.+clump+blade*.62;
    tint=mix(tint,vec3(.27,.24,.10),dry*.40);
    vec2 fall=litter(p,.30,.14,px);
    tint=mix(tint,mix(vec3(.26,.15,.05),vec3(.36,.30,.09),fall.y),fall.x*.8);
    bump=blade*.007+clump*.02;
  } else if(code>2.5&&code<3.5) {
    // Packed earth with fallen leaves.
    vec2 q=p/.13;vec2 cell=floor(q);vec2 off=hash22(cell)*.6+.2;
    vec2 e=fract(q)-off;float t=hash21(cell+9.)*6.28;
    e=mat2(cos(t),-sin(t),sin(t),cos(t))*e;
    float leaf=(1.-smoothstep(.8,1.,length(e/vec2(.30,.13))))*step(.55,hash21(cell+4.))*(1.-smoothstep(.03,.1,px));
    tint*=1.+wear*1.6+grain(p,.03,px)*.5;
    tint=mix(tint,mix(vec3(.30,.16,.05),vec3(.34,.29,.09),hash21(cell+2.)),leaf*.8);
    bump=grain(p,.05,px)*.012+leaf*.004;
  } else if(code>1.5&&code<2.5) {
    vec2 e=(fract(p/.06)-.5)*.06;
    float dome=(1.-smoothstep(.009,.017,length(e)))*(1.-smoothstep(.012,.04,px));
    tint*=1.+wear+dome*.16;
    bump=dome*.005;
  } else if(code>.5&&code<1.5) {
    float slot=smoothstep(.006,.010,abs(fract(p.x/.045)-.5)*.045);
    tint*=mix(.18,1.,mix(.55,slot,1.-smoothstep(.01,.04,px)));
  } else if(code<.5) {
    // Coloured concrete lanes: 1.13 m strips counted from 2.2 m left of the centre line, cut every 2.6 m.
    float strip_=floor((p.y+2.2)/1.13),run=p.x/2.6;
    float across=abs(fract((p.y+2.2)/1.13+.5)-.5)*1.13,along=abs(fract(run+.5)-.5)*2.6;
    float line=1.-smoothstep(.007,.007+max(px,.005),min(across,along));
    float soft=1.-smoothstep(.15,.6,px);
    float broom=(value(vec2(p.x*260.,p.y*6.))-.5)*(1.-smoothstep(.003,.012,px));
    tint*=1.+wear*1.2+damp+spots+fine*.7+broom*.08+(hash21(vec2(floor(run+.5),strip_))-.5)*.16*soft;
    tint*=1.-.12*(1.-smoothstep(0.,.10,min(across,along)))*soft;
    tint*=mix(1.,.66,line*soft*min(1.,.016/max(px,.001)));
    bump=broom*.0008-line*.005;
  } else tint*=1.+wear*.8+fine*.5;
  diffuseColor.rgb=max(tint,0.);
}
`
// Derivative bump, as in the standard bump map chunk.
const relief=`
{
  vec3 sx=dFdx(vViewPosition),sy=dFdy(vViewPosition);
  vec3 r1=cross(sy,normal),r2=cross(normal,sx);
  float det=dot(sx,r1)*faceDirection;
  vec3 slope=sign(det)*(dFdx(bump)*r1+dFdy(bump)*r2);
  normal=normalize(abs(det)*normal+clamp(slope,-abs(det),abs(det)));
}
`

const foliage=`
{
  float code=floor(vFinish*10.+.5);
  vec2 p=vSpot;
  float px=max(length(dFdx(p)),length(dFdy(p)));
  vec3 tint=diffuseColor.rgb;
  if(code>7.5&&code<9.5) {
    // Overlapping leaves on a card. Distant cards close up to a solid crown.
    bool thin=code<8.5;
    vec2 unit=thin?vec2(.085,.046):vec2(.17,.17);
    float cover=0.,best=0.;
    // street_flora cards sit at u -48 to -8, one card per 8 m cell, cut to a ragged round cluster.
    vec2 mid=(floor(p/8.)+.5)*8.;bool cut=p.x<-8.&&p.x>-48.;
    for(int k=0;k<5;k++) {
      vec2 shift=k==0?vec2(0):k==1?vec2(.5,.27):k==2?vec2(.27,.61):k==3?vec2(.77,.83):vec2(.11,.42);
      vec2 q=p/unit+shift;vec2 cell=floor(q)+float(k)*37.;
      vec2 nudge=(hash22(cell)-.5)*.34,e=fract(q)-.5-nudge;
      if(cut&&length((floor(q)+.5+nudge-shift)*unit-mid)>.36+.16*hash21(cell+5.))continue;
      float t=thin?(hash21(cell+3.)-.5)*.9:hash21(cell+3.)*6.28;
      e=mat2(cos(t),-sin(t),sin(t),cos(t))*e;
      float r=length(e/(thin?vec2(.46,.20):vec2(.47,.23)));
      if(r<1.&&hash21(cell+8.)>(thin?.30:.24)) {
        float shade=.72+.56*hash21(cell+1.);
        if(shade>best){best=shade;cover=1.-.22*smoothstep(.10,.0,abs(e.y));}
      }
    }
    float far=smoothstep(.05,.16,px);
    if(best==0.&&(hash21(floor(p/unit)+.5)>far||cut&&length(p-mid)>.36+.16*value(p*7.))) discard;
    tint*=mix(best==0.?.7:best*cover,1.,far);
  } else if(code>6.5&&code<7.5) {
    // Palm frond: u runs along the rib and v across, in metres.
    float stripe=abs(fract(p.x/.052+abs(p.y)*6.)-.5)*2.;
    float far=smoothstep(.02,.07,px);
    if(abs(p.y)>.02&&stripe>.66&&far<.5) discard;
    tint*=mix(.78+.4*(1.-stripe),1.,far);
  } else if(code>5.5&&code<6.5) {
    // Blades standing on v=0. v is normalised to 1 at the tallest tip.
    px=length(vec2(dFdx(p.x),dFdy(p.x)));
    float id=floor(p.x/.028);
    float top=.55+.45*hash21(vec2(id,2.));
    float half_=abs(fract(p.x/.028)-.5-(hash21(vec2(id,5.))-.5)*.5*p.y);
    float far=smoothstep(.01,.03,px);
    if(far<.5&&(p.y>top||half_>.46*(1.-p.y/top)+.04)) discard;
    tint*=mix((.62+.5*p.y)*(.82+.36*hash21(vec2(id,7.))),1.,far);
  } else if(code>4.5&&code<5.5) {
    float ridge=value(vec2(p.x*34.,p.y*5.))-.5;
    tint*=1.+ridge*.42*(1.-smoothstep(.02,.07,px))+grain(p,.35,px)*.3;
  }
  diffuseColor.rgb=tint;
}
`

function patch(material,body,normals) {
  material.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec2 vSpot;\nvarying float vFinish;\n'+shader.vertexShader
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvSpot=vec2(uv.x,1.-uv.y);vFinish=color.a;')
    shader.fragmentShader=shared+shader.fragmentShader
      .replace('#include <color_fragment>','#include <color_fragment>\n'+body)
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+normals)
  }
  material.customProgramCacheKey=()=>'street-'+material.name
}

// glTF stores v downwards, so the vertex shader turns it back up.
// Only materials from the street kit have metre UVs and a finish in alpha.
export function streetFinish(root) {
  root.traverse(({geometry,material})=>{
    if(!geometry||!material||!['Ground','Foliage'].includes(material.name))return
    if(geometry.attributes.color?.itemSize!==4||!geometry.attributes.uv)return
    if(material.name==='Ground')patch(material,ground,relief)
    else patch(material,foliage,'')
  })
  return root
}
