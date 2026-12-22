import * as T from 'three';

// Use the depth silhouette, not a wireframe, to outline upholstered furniture and foliage.
export function inkPass(renderer,camera) {
  const target=new T.WebGLRenderTarget(1,1,{depthTexture:new T.DepthTexture(1,1),samples:4});
  target.texture.colorSpace=T.SRGBColorSpace;
  const post=new T.Scene(), lens=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const uniforms={albedo:{value:target.texture},zbuf:{value:target.depthTexture},texel:{value:new T.Vector2()},clip:{value:new T.Vector2(camera.near,camera.far)}};
  const shader=new T.ShaderMaterial({
    uniforms,depthWrite:false,depthTest:false,
    vertexShader:`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader:`
    varying vec2 st;
    uniform sampler2D albedo,zbuf;
    uniform vec2 texel, clip;
    float dist(vec2 off){
      float z=texture2D(zbuf,st+off*texel).x;
      return clip.x*clip.y/mix(clip.y,clip.x,z);
    }
    float line(vec2 dir,float z){
      float a=dist(dir)/z-1., b=dist(-dir)/z-1.;
      return smoothstep(.005,.046,max(a,b)-min(abs(a),abs(b)));
    }
    // Opposite depth samples cancel on flat slopes and emphasise concave seams.
    float contact(vec2 dir,float z){
      vec2 delta=1.-vec2(dist(dir),dist(-dir))/z;
      float change=max(abs(delta.x),abs(delta.y));
      return smoothstep(.002,.035,delta.x+delta.y)*(1.-smoothstep(.05,.28,change));
    }
    void main(){
      vec3 c=texture2D(albedo,st).rgb;
      float z=dist(vec2(0.));
      float k=max(line(vec2(1.,0.),z),line(vec2(0.,1.),z));
      k*=1.-smoothstep(44.,80.,z);
      float ao=contact(vec2(4.,0.),z)+contact(vec2(0.,4.),z);
      ao+=contact(vec2(6.,6.),z)+contact(vec2(6.,-6.),z);
      c*=1.-vec3(.115,.125,.098)*ao*(1.-smoothstep(8.,26.,z));
      c=mix(c,vec3(.009,.015,.025),k*.77);
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }`
  });
  post.add(new T.Mesh(new T.PlaneGeometry(2,2),shader));
  const size=new T.Vector2();
  return scene=>{
    renderer.getDrawingBufferSize(size);
    if(target.width!==size.x||target.height!==size.y){
      target.setSize(size.x,size.y);
      uniforms.texel.value.set(1/size.x,1/size.y);
    }
    renderer.setRenderTarget(target);
    renderer.render(scene,camera);
    renderer.setRenderTarget(null);
    renderer.render(post,lens);
  };
}
