const canvas = document.getElementById("webgl");

const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true
});

renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(
    60,
    window.innerWidth / window.innerHeight,
    0.1,
    100
);

camera.position.z = 6;

/* ==================================================
   1. Shader 背景（数据流）
================================================== */

const uniforms = {
    uTime: { value: 0 },
    uResolution: {
        value: new THREE.Vector2(window.innerWidth, window.innerHeight)
    }
};

const shaderMat = new THREE.ShaderMaterial({

    uniforms,
    transparent: true,

    vertexShader: `
        void main(){
            gl_Position = vec4(position,1.0);
        }
    `,

    fragmentShader: `
        uniform float uTime;
        uniform vec2 uResolution;

        float hash(vec2 p){
            return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453);
        }

        float noise(vec2 p){
            vec2 i = floor(p);
            vec2 f = fract(p);

            float a = hash(i);
            float b = hash(i+vec2(1.0,0.0));
            float c = hash(i+vec2(0.0,1.0));
            float d = hash(i+vec2(1.0,1.0));

            vec2 u = f*f*(3.0-2.0*f);

            return mix(a,b,u.x)
                 + (c-a)*u.y*(1.0-u.x)
                 + (d-b)*u.x*u.y;
        }

        void main(){

            vec2 uv = gl_FragCoord.xy / uResolution.xy;
            uv -= 0.5;
            uv.x *= uResolution.x / uResolution.y;

            float t = uTime * 0.1;

            float n = noise(uv * 6.0 + t);

            float glow = smoothstep(0.4, 0.9, n);

            vec3 col = vec3(0.0, 0.9, 1.0) * glow;

            float vignette = 1.0 - length(uv) * 1.2;

            col *= vignette;

            gl_FragColor = vec4(col, glow * 0.55);
        }
    `
});

const bg = new THREE.Mesh(
    new THREE.PlaneGeometry(2,2),
    shaderMat
);

scene.add(bg);

/* ==================================================
   2. 粒子云（修复重点）
================================================== */

const COUNT = 420; // ↑ 增强密度（关键）

const geometry = new THREE.BufferGeometry();
const positions = new Float32Array(COUNT * 3);
const velocity = [];

for (let i = 0; i < COUNT; i++) {

    positions[i*3]     = (Math.random()-0.5) * 10;
    positions[i*3+1]   = (Math.random()-0.5) * 6;
    positions[i*3+2]   = (Math.random()-0.5) * 4;

    velocity.push({
        x:(Math.random()-0.5)*0.003,
        y:(Math.random()-0.5)*0.003,
        z:(Math.random()-0.5)*0.002
    });
}

geometry.setAttribute(
    "position",
    new THREE.BufferAttribute(positions,3)
);

/* ⭐ 关键修复：粒子可见性 */

const material = new THREE.PointsMaterial({

    color: 0x00eaff,

    size: 0.06,           // ⭐ 关键：放大
    sizeAttenuation: true,

    transparent: true,
    opacity: 1.0,

    blending: THREE.AdditiveBlending // ⭐ 发光关键
});

const points = new THREE.Points(geometry, material);

scene.add(points);

/* ==================================================
   3. 动画
================================================== */

function animate(){

    requestAnimationFrame(animate);

    uniforms.uTime.value += 0.01;

    const pos = geometry.attributes.position.array;

    for(let i=0;i<COUNT;i++){

        pos[i*3]   += velocity[i].x;
        pos[i*3+1] += velocity[i].y;
        pos[i*3+2] += velocity[i].z;

        if(Math.abs(pos[i*3]) > 5) velocity[i].x *= -1;
        if(Math.abs(pos[i*3+1]) > 3) velocity[i].y *= -1;
        if(Math.abs(pos[i*3+2]) > 2) velocity[i].z *= -1;
    }

    geometry.attributes.position.needsUpdate = true;

    points.rotation.y += 0.001;

    renderer.render(scene, camera);
}

animate();

/* ==================================================
   resize
================================================== */

window.addEventListener("resize", ()=>{

    renderer.setSize(window.innerWidth, window.innerHeight);

    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();

    uniforms.uResolution.value.set(
        window.innerWidth,
        window.innerHeight
    );
});
